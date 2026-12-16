"""AI inference module for people counting using pretrained YOLO11m + adaptive tiling."""

from __future__ import annotations

import base64
import io
import os
import statistics
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont, ImageOps
from ultralytics import YOLO

PERSON_CLASS_ID = 0  # COCO dataset class index for "person"
DEFAULT_CONFIDENCE = 0.30
GLOBAL_IMGSZ = 1280
TILE_IMGSZ = 960
YOLO_IOU_THRESHOLD = 0.60
NMS_IOU_THRESHOLD = 0.58
TILE_OVERLAP = 0.25
VALID_MODES = {"auto", "standard", "crowd"}

_MODELS_DIR = Path(__file__).resolve().parent.parent / "models"
_PREFERRED_LOCAL = _MODELS_DIR / "yolo11m.pt"
DEFAULT_MODEL_NAME = os.getenv(
    "MODEL_PATH",
    str(_PREFERRED_LOCAL) if _PREFERRED_LOCAL.exists() else "yolo11m.pt",
)


@dataclass
class _RawBox:
    x1: float
    y1: float
    x2: float
    y2: float
    confidence: float
    from_global: bool
    touches_seam: bool = False

    @property
    def width(self) -> float:
        return max(0.0, self.x2 - self.x1)

    @property
    def height(self) -> float:
        return max(0.0, self.y2 - self.y1)

    @property
    def area(self) -> float:
        return self.width * self.height


@dataclass
class Detection:
    index: int
    confidence: float
    bbox: list[int]  # [x1, y1, x2, y2]

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.index,
            "label": "person",
            "confidence": round(self.confidence, 4),
            "bbox": self.bbox,
        }


@dataclass
class CountResult:
    count: int
    detections: list[Detection]
    annotated_image_data_url: str
    image_width: int
    image_height: int
    inference_ms: float
    model_name: str
    confidence_threshold: float
    mode_requested: str
    tiling_used: bool


def _box_iou_and_containment(a: _RawBox, b: _RawBox) -> tuple[float, float, float]:
    """Return (iou, overlap_over_smaller, smaller_over_larger)."""
    ix1 = max(a.x1, b.x1)
    iy1 = max(a.y1, b.y1)
    ix2 = min(a.x2, b.x2)
    iy2 = min(a.y2, b.y2)
    inter = max(0.0, ix2 - ix1) * max(0.0, iy2 - iy1)
    if inter <= 0.0:
        return 0.0, 0.0, 0.0

    area_a = a.area
    area_b = b.area
    union = area_a + area_b - inter
    iou = inter / union if union > 0 else 0.0

    smaller = min(area_a, area_b)
    larger = max(area_a, area_b)
    containment = inter / smaller if smaller > 0 else 0.0
    area_ratio = smaller / larger if larger > 0 else 0.0
    return iou, containment, area_ratio


class PeopleCounter:
    """High-accuracy people counter using YOLO11m, high-res inference, and adaptive tiling."""

    def __init__(self, model_path: str = DEFAULT_MODEL_NAME) -> None:
        self.model_path = model_path
        self._model: YOLO | None = None

    @property
    def model(self) -> YOLO:
        if self._model is None:
            self._model = YOLO(self.model_path)
        return self._model

    def warmup(self) -> None:
        """Load model weights eagerly at startup."""
        _ = self.model

    def _predict_boxes(
        self,
        image: Image.Image,
        confidence: float,
        imgsz: int,
        from_global: bool,
        offset_x: int = 0,
        offset_y: int = 0,
        max_det: int = 500,
    ) -> list[_RawBox]:
        results = self.model.predict(
            source=image,
            classes=[PERSON_CLASS_ID],
            conf=confidence,
            iou=YOLO_IOU_THRESHOLD,
            imgsz=imgsz,
            max_det=max_det,
            verbose=False,
        )
        raw_boxes: list[_RawBox] = []
        boxes = results[0].boxes if results else None
        if boxes is not None and len(boxes) > 0:
            for coords, conf in zip(boxes.xyxy.tolist(), boxes.conf.tolist()):
                x1, y1, x2, y2 = coords
                raw_boxes.append(
                    _RawBox(
                        x1=x1 + offset_x,
                        y1=y1 + offset_y,
                        x2=x2 + offset_x,
                        y2=y2 + offset_y,
                        confidence=float(conf),
                        from_global=from_global,
                    )
                )
        return raw_boxes

    @staticmethod
    def _should_use_tiling(global_boxes: list[_RawBox], img_height: int, mode: str) -> bool:
        if mode == "crowd":
            return True
        if mode == "standard":
            return False
        # Auto mode: trigger tiling for dense crowds or very wide-angle shots with tiny people
        if len(global_boxes) >= 15:
            return True
        if len(global_boxes) >= 5:
            median_h = statistics.median(b.height for b in global_boxes)
            if median_h < img_height * 0.16:
                return True
        return False

    def _run_tiled_pass(
        self,
        image: Image.Image,
        confidence: float,
    ) -> list[_RawBox]:
        width, height = image.size
        if width < 400 or height < 300:
            return []

        tile_w = int(round(width * (0.5 + TILE_OVERLAP / 2.0)))
        tile_h = int(round(height * (0.5 + TILE_OVERLAP / 2.0)))
        xs = [0, max(0, width - tile_w)]
        ys = [0, max(0, height - tile_h)]

        tile_boxes: list[_RawBox] = []
        margin = 4.0

        for row_idx, y0 in enumerate(ys):
            y1 = min(height, y0 + tile_h)
            for col_idx, x0 in enumerate(xs):
                x1 = min(width, x0 + tile_w)
                crop = image.crop((x0, y0, x1, y1))
                preds = self._predict_boxes(
                    crop,
                    confidence=confidence,
                    imgsz=TILE_IMGSZ,
                    from_global=False,
                    offset_x=x0,
                    offset_y=y0,
                    max_det=300,
                )
                for box in preds:
                    touches_internal_left = col_idx == 1 and (box.x1 - x0) <= margin
                    touches_internal_right = col_idx == 0 and (x1 - box.x2) <= margin
                    touches_internal_top = row_idx == 1 and (box.y1 - y0) <= margin
                    touches_internal_bottom = row_idx == 0 and (y1 - box.y2) <= margin
                    touches_seam = (
                        touches_internal_left
                        or touches_internal_right
                        or touches_internal_top
                        or touches_internal_bottom
                    )
                    box.touches_seam = touches_seam

                    # Drop tiny sliver artifacts along internal tile borders
                    if (touches_internal_left or touches_internal_right) and box.width < 22:
                        continue
                    if (touches_internal_top or touches_internal_bottom) and box.height < 32:
                        continue
                    tile_boxes.append(box)

        return tile_boxes

    @staticmethod
    def _merge_boxes(candidates: list[_RawBox]) -> list[_RawBox]:
        if not candidates:
            return []

        # Sort by confidence, giving full-frame boxes priority over tile-seam fragments
        ordered = sorted(
            candidates,
            key=lambda b: b.confidence + (0.05 if b.from_global else (-0.05 if b.touches_seam else 0.0)),
            reverse=True,
        )

        kept: list[_RawBox] = []
        for cand in ordered:
            duplicate = False
            for existing in kept:
                iou, containment, area_ratio = _box_iou_and_containment(existing, cand)
                if iou >= NMS_IOU_THRESHOLD:
                    duplicate = True
                    break
                # Any tile box clipped at an internal seam that mostly sits inside an
                # already-accepted box is a split torso/head duplicate (not a new person).
                if cand.touches_seam and containment >= 0.65:
                    duplicate = True
                    break
                # Suppress duplicate partial torso/head box nested inside a full-body box
                if containment >= 0.85 and area_ratio >= 0.25:
                    duplicate = True
                    break
            if not duplicate:
                kept.append(cand)
        return kept

    def count_people(
        self,
        image: Image.Image,
        confidence: float = DEFAULT_CONFIDENCE,
        mode: str = "auto",
    ) -> CountResult:
        """Detect and count people in a single PIL image."""
        normalized_mode = mode if mode in VALID_MODES else "auto"
        normalized = ImageOps.exif_transpose(image).convert("RGB")
        width, height = normalized.size

        start = time.perf_counter()

        global_boxes = self._predict_boxes(
            normalized,
            confidence=confidence,
            imgsz=GLOBAL_IMGSZ,
            from_global=True,
            max_det=500,
        )

        tiling_used = self._should_use_tiling(global_boxes, height, normalized_mode)
        if tiling_used:
            tile_boxes = self._run_tiled_pass(normalized, confidence=confidence)
            merged = self._merge_boxes(global_boxes + tile_boxes)
        else:
            merged = self._merge_boxes(global_boxes)

        elapsed_ms = (time.perf_counter() - start) * 1000.0

        # Sort left-to-right so numbered labels are easy to follow visually
        merged.sort(key=lambda b: (b.x1, b.y1))
        detections = [
            Detection(
                index=idx,
                confidence=b.confidence,
                bbox=[
                    max(0, int(round(b.x1))),
                    max(0, int(round(b.y1))),
                    min(width, int(round(b.x2))),
                    min(height, int(round(b.y2))),
                ],
            )
            for idx, b in enumerate(merged, start=1)
        ]

        annotated = self._draw_annotations(normalized, detections)
        data_url = self._encode_jpeg_data_url(annotated)

        return CountResult(
            count=len(detections),
            detections=detections,
            annotated_image_data_url=data_url,
            image_width=width,
            image_height=height,
            inference_ms=round(elapsed_ms, 1),
            model_name=os.path.basename(self.model_path),
            confidence_threshold=round(confidence, 2),
            mode_requested=normalized_mode,
            tiling_used=tiling_used,
        )

    @staticmethod
    def _draw_annotations(image: Image.Image, detections: list[Detection]) -> Image.Image:
        annotated = image.copy()
        draw = ImageDraw.Draw(annotated)
        is_dense = len(detections) > 15

        line_width = max(2, min(image.width, image.height) // (360 if is_dense else 240))
        font_size = max(11 if is_dense else 13, min(image.width, image.height) // (54 if is_dense else 36))

        try:
            font = ImageFont.load_default(size=font_size)
        except TypeError:
            font = ImageFont.load_default()

        box_color = (13, 148, 136)  # Teal accent matching course theme
        text_bg = (15, 23, 42)      # Dark navy badge
        text_fg = (255, 255, 255)

        for det in detections:
            x1, y1, x2, y2 = det.bbox
            draw.rectangle([x1, y1, x2, y2], outline=box_color, width=line_width)

            label = f"#{det.index}" if is_dense else f"#{det.index} {int(round(det.confidence * 100))}%"
            text_bbox = draw.textbbox((0, 0), label, font=font)
            tw = text_bbox[2] - text_bbox[0]
            th = text_bbox[3] - text_bbox[1]
            pad_x, pad_y = (3, 2) if is_dense else (5, 3)

            badge_y1 = max(0, y1 - th - 2 * pad_y)
            badge_y2 = badge_y1 + th + 2 * pad_y
            badge_x1 = max(0, x1)
            badge_x2 = min(image.width, badge_x1 + tw + 2 * pad_x)

            draw.rectangle([badge_x1, badge_y1, badge_x2, badge_y2], fill=text_bg)
            draw.text((badge_x1 + pad_x, badge_y1 + pad_y - text_bbox[1]), label, fill=text_fg, font=font)

        return annotated

    @staticmethod
    def _encode_jpeg_data_url(image: Image.Image) -> str:
        buffer = io.BytesIO()
        image.save(buffer, format="JPEG", quality=88)
        encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
        return f"data:image/jpeg;base64,{encoded}"
