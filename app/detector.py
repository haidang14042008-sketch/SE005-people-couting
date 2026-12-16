"""AI inference module for people counting: Adaptive Multi-Scale YOLO11m + YuNet Face Fusion."""

from __future__ import annotations

import base64
import io
import math
import os
import statistics
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
from ultralytics import YOLO

PERSON_CLASS_ID = 0  # COCO dataset class index for "person"
DEFAULT_CONFIDENCE = 0.30
NATIVE_IMGSZ = 640   # Native YOLO11 scale — optimal for close-up portraits/selfies
HIGHRES_IMGSZ = 1280 # High-res scale — optimal for distant/medium crowds
TILE_IMGSZ = 960
YOLO_IOU_THRESHOLD = 0.60
NMS_IOU_THRESHOLD = 0.55
TILE_OVERLAP = 0.25
FACE_SCORE_NORMAL = 0.68
FACE_SCORE_CROWD = 0.50
FACE_MAX_SIDE = 1600
VALID_MODES = {"auto", "standard", "crowd", "live"}

_MODELS_DIR = Path(__file__).resolve().parent.parent / "models"
_PREFERRED_LOCAL = _MODELS_DIR / "yolo11m.pt"
_DEFAULT_YUNET = _MODELS_DIR / "face_detection_yunet_2023mar.onnx"

DEFAULT_MODEL_NAME = os.getenv(
    "MODEL_PATH",
    str(_PREFERRED_LOCAL) if _PREFERRED_LOCAL.exists() else "yolo11m.pt",
)
DEFAULT_FACE_MODEL_PATH = os.getenv(
    "FACE_MODEL_PATH",
    str(_DEFAULT_YUNET),
)


@dataclass
class _RawBox:
    x1: float
    y1: float
    x2: float
    y2: float
    confidence: float
    source: str  # "global_640", "global_1280", "tile", "face"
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

    @property
    def cx(self) -> float:
        return (self.x1 + self.x2) / 2.0

    @property
    def cy(self) -> float:
        return (self.y1 + self.y2) / 2.0


@dataclass
class Detection:
    index: int
    confidence: float
    bbox: list[int]  # [x1, y1, x2, y2]
    source: str = "body"

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.index,
            "label": "person" if self.source != "face" else "person (face)",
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
    strategy_used: str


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
    """Adaptive multi-scale YOLO11m people counter with YuNet face-body fusion."""

    def __init__(
        self,
        model_path: str = DEFAULT_MODEL_NAME,
        face_model_path: str = DEFAULT_FACE_MODEL_PATH,
    ) -> None:
        self.model_path = model_path
        self.face_model_path = face_model_path
        self._model: YOLO | None = None
        self._face_detector: Any | None = None
        self._face_detector_loaded = False

    @property
    def model(self) -> YOLO:
        if self._model is None:
            self._model = YOLO(self.model_path)
        return self._model

    def _get_face_detector(self) -> Any | None:
        if not self._face_detector_loaded:
            self._face_detector_loaded = True
            if (
                hasattr(cv2, "FaceDetectorYN")
                and self.face_model_path
                and Path(self.face_model_path).exists()
            ):
                self._face_detector = cv2.FaceDetectorYN.create(
                    self.face_model_path,
                    "",
                    (320, 320),
                    score_threshold=FACE_SCORE_CROWD,
                    nms_threshold=0.35,
                    top_k=500,
                )
        return self._face_detector

    def warmup(self) -> None:
        """Load model weights eagerly at startup."""
        _ = self.model
        _ = self._get_face_detector()

    def _predict_boxes(
        self,
        image: Image.Image,
        confidence: float,
        imgsz: int,
        source: str,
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
                        source=source,
                    )
                )
        return raw_boxes

    @staticmethod
    def _dedup_faces(faces: list[_RawBox]) -> list[_RawBox]:
        if len(faces) <= 1:
            return faces
        ordered = sorted(faces, key=lambda b: b.confidence, reverse=True)
        kept: list[_RawBox] = []
        for cand in ordered:
            dup = False
            for existing in kept:
                iou, containment, _ = _box_iou_and_containment(existing, cand)
                if iou >= 0.35 or containment >= 0.70:
                    dup = True
                    break
            if not dup:
                kept.append(cand)
        return kept

    def _detect_faces(
        self,
        image: Image.Image,
        dense_crowd: bool = False,
        confidence: float = DEFAULT_CONFIDENCE,
    ) -> list[_RawBox]:
        detector = self._get_face_detector()
        if detector is None:
            return []

        base_th = FACE_SCORE_CROWD if dense_crowd else FACE_SCORE_NORMAL
        score_th = max(0.45, min(0.85, base_th + (confidence - DEFAULT_CONFIDENCE) * 0.5))
        min_face_px = 10.0 if dense_crowd else 14.0
        detector.setScoreThreshold(score_th)

        rgb = np.array(image)
        bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        orig_h, orig_w = bgr.shape[:2]

        face_boxes: list[_RawBox] = []

        # Pass A: Full-frame face detection
        scale = 1.0
        max_side = max(orig_w, orig_h)
        if max_side > FACE_MAX_SIDE:
            scale = FACE_MAX_SIDE / float(max_side)
            new_w = max(1, int(round(orig_w * scale)))
            new_h = max(1, int(round(orig_h * scale)))
            resized = cv2.resize(bgr, (new_w, new_h), interpolation=cv2.INTER_AREA)
        else:
            resized = bgr
            new_w, new_h = orig_w, orig_h

        detector.setInputSize((new_w, new_h))
        _, faces = detector.detect(resized)
        if faces is not None and len(faces) > 0:
            inv = 1.0 / scale
            for row in faces:
                x, y = float(row[0]) * inv, float(row[1]) * inv
                w, h = float(row[2]) * inv, float(row[3]) * inv
                score = float(row[-1])
                if score < score_th or w < min_face_px or h < min_face_px:
                    continue
                face_boxes.append(
                    _RawBox(
                        x1=max(0.0, x),
                        y1=max(0.0, y),
                        x2=min(float(orig_w), x + w),
                        y2=min(float(orig_h), y + h),
                        confidence=score,
                        source="face",
                    )
                )

        # Pass B: Upscaled 2x2 overlapping tiled face detection for dense crowds
        # (recovers small back-row, masked, and half-occluded faces)
        if dense_crowd and orig_w >= 400 and orig_h >= 300:
            tile_w = int(round(orig_w * (0.5 + TILE_OVERLAP / 2.0)))
            tile_h = int(round(orig_h * (0.5 + TILE_OVERLAP / 2.0)))
            xs = [0, max(0, orig_w - tile_w)]
            ys = [0, max(0, orig_h - tile_h)]

            for y0 in ys:
                y1 = min(orig_h, y0 + tile_h)
                for x0 in xs:
                    x1 = min(orig_w, x0 + tile_w)
                    crop = bgr[y0:y1, x0:x1]
                    ch, cw = crop.shape[:2]
                    up_scale = 2.0 if max(cw, ch) < 900 else 1.5
                    up_w = min(FACE_MAX_SIDE, int(round(cw * up_scale)))
                    up_h = min(FACE_MAX_SIDE, int(round(ch * up_scale)))
                    eff_sx = up_w / float(cw)
                    eff_sy = up_h / float(ch)
                    up_crop = cv2.resize(crop, (up_w, up_h), interpolation=cv2.INTER_CUBIC)
                    detector.setInputSize((up_w, up_h))
                    _, tfaces = detector.detect(up_crop)
                    if tfaces is not None and len(tfaces) > 0:
                        for row in tfaces:
                            x = x0 + float(row[0]) / eff_sx
                            y = y0 + float(row[1]) / eff_sy
                            w = float(row[2]) / eff_sx
                            h = float(row[3]) / eff_sy
                            score = float(row[-1])
                            if score < score_th or w < min_face_px or h < min_face_px:
                                continue
                            face_boxes.append(
                                _RawBox(
                                    x1=max(0.0, x),
                                    y1=max(0.0, y),
                                    x2=min(float(orig_w), x + w),
                                    y2=min(float(orig_h), y + h),
                                    confidence=score,
                                    source="face",
                                )
                            )

        return self._dedup_faces(face_boxes)

    @staticmethod
    def _needs_highres_pass(boxes_640: list[_RawBox], img_height: int, mode: str) -> bool:
        if mode == "crowd":
            return True
        if len(boxes_640) == 0:
            # Double-check at 1280px in case distant tiny people were invisible at 640px
            return True
        if len(boxes_640) >= 6:
            return True
        # If every person is already huge (close-up portrait/selfie), 640px is optimal
        smallest_h = min(b.height for b in boxes_640)
        return smallest_h < img_height * 0.35

    @staticmethod
    def _should_use_tiling(global_boxes: list[_RawBox], img_height: int, mode: str) -> bool:
        if mode == "crowd":
            return True
        if mode == "standard":
            return False
        if len(global_boxes) >= 15:
            return True
        if len(global_boxes) >= 5:
            median_h = statistics.median(b.height for b in global_boxes)
            if median_h < img_height * 0.16:
                return True
        return False

    def _run_tiled_pass(self, image: Image.Image, confidence: float) -> list[_RawBox]:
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
                    source="tile",
                    offset_x=x0,
                    offset_y=y0,
                    max_det=300,
                )
                for box in preds:
                    touches_internal_left = col_idx == 1 and (box.x1 - x0) <= margin
                    touches_internal_right = col_idx == 0 and (x1 - box.x2) <= margin
                    touches_internal_top = row_idx == 1 and (box.y1 - y0) <= margin
                    touches_internal_bottom = row_idx == 0 and (y1 - box.y2) <= margin
                    box.touches_seam = (
                        touches_internal_left
                        or touches_internal_right
                        or touches_internal_top
                        or touches_internal_bottom
                    )
                    if (touches_internal_left or touches_internal_right) and box.width < 22:
                        continue
                    if (touches_internal_top or touches_internal_bottom) and box.height < 32:
                        continue
                    tile_boxes.append(box)
        return tile_boxes

    @staticmethod
    def _is_same_head_nested_duplicate(a: _RawBox, b: _RawBox, containment: float) -> bool:
        """Detect upper-body vs full-body double-boxes of the SAME person (e.g. seated at a table).

        Unlike a child standing in front of an adult (whose head sits much lower or shifted aside),
        an upper-body box and full-body box of the same person share the same top head edge,
        horizontal center, and shoulder width.
        """
        if containment < 0.78:
            return False
        larger, smaller = (a, b) if a.area >= b.area else (b, a)
        if larger.width <= 0 or larger.height <= 0:
            return False

        top_diff = abs(smaller.y1 - larger.y1)
        center_x_diff = abs(smaller.cx - larger.cx)
        width_ratio = smaller.width / larger.width

        same_top = top_diff <= max(14.0, larger.height * 0.16)
        same_col = center_x_diff <= max(14.0, larger.width * 0.24)
        similar_width = width_ratio >= 0.55
        return same_top and same_col and similar_width

    @staticmethod
    def _merge_body_boxes(candidates: list[_RawBox], img_height: int) -> list[_RawBox]:
        if not candidates:
            return []

        def priority(b: _RawBox) -> float:
            # Prefer native 640px for large close-up bodies, 1280px for medium/small bodies,
            # and penalize tile-seam clipped boxes.
            bonus = 0.0
            if b.source == "global_640" and b.height >= img_height * 0.45:
                bonus = 0.08
            elif b.source == "global_1280" and b.height < img_height * 0.45:
                bonus = 0.06
            elif b.source == "tile" and b.touches_seam:
                bonus = -0.08
            return b.confidence + bonus

        ordered = sorted(candidates, key=priority, reverse=True)
        kept: list[_RawBox] = []
        for cand in ordered:
            duplicate = False
            for existing in kept:
                iou, containment, area_ratio = _box_iou_and_containment(existing, cand)
                if iou >= NMS_IOU_THRESHOLD:
                    duplicate = True
                    break
                # Suppress same-person upper-body vs full-body nested boxes (e.g. behind a table)
                if PeopleCounter._is_same_head_nested_duplicate(existing, cand, containment):
                    duplicate = True
                    break
                # Suppress tile-seam fragments that sit inside an already-accepted box
                if cand.source == "tile" and cand.touches_seam and containment >= 0.65:
                    duplicate = True
                    break
                if cand.source == "tile" and containment >= 0.85 and area_ratio >= 0.30:
                    duplicate = True
                    break
            if not duplicate:
                kept.append(cand)
        return kept

    @staticmethod
    def _face_belongs_to_body_head(face: _RawBox, body: _RawBox) -> float | None:
        """Return normalized head-match distance if `face` sits in `body`'s head zone, else None.

        Using a tight upper-head zone prevents a front-row person's face (which sits near the
        middle/lower half of a back-row person's tall body box) from stealing the back-row box.
        """
        if body.width <= 0 or body.height <= 0:
            return None
        if face.width > body.width * 1.15 or face.height > body.height * 1.15:
            return None

        aspect = body.height / body.width
        # Full/standing bodies have their head in the top ~42%;
        # compact head-and-shoulders boxes (aspect < 1.7) have their head in the top ~65%.
        head_zone_ratio = 0.42 if aspect >= 1.7 else 0.65

        pad_x = max(6.0, body.width * 0.14)
        # Keep top margin tight so a 2nd-row face standing directly above a tall
        # front-row body box is never swallowed by the front-row box.
        pad_y_top = min(8.0, face.height * 0.20)

        in_x = (body.x1 - pad_x) <= face.cx <= (body.x2 + pad_x)
        in_y = (body.y1 - pad_y_top) <= face.cy <= (body.y1 + body.height * head_zone_ratio)
        # Also verify the top of the face isn't way below the top of the body box
        top_ok = (face.y1 - body.y1) <= max(face.height * 0.9, body.height * (0.28 if aspect >= 1.7 else 0.42))

        if not (in_x and in_y and top_ok):
            return None

        expected_head_y = body.y1 + min(body.height * 0.18, face.height * 0.75)
        norm_dx = (face.cx - body.cx) / max(1.0, body.width)
        norm_dy = (face.cy - expected_head_y) / max(1.0, body.height)
        return math.hypot(norm_dx, norm_dy)

    @staticmethod
    def _fuse_unmatched_faces(
        body_boxes: list[_RawBox],
        face_boxes: list[_RawBox],
        img_width: int,
        img_height: int,
    ) -> list[_RawBox]:
        """Match faces 1-to-1 to body boxes by globally closest head match; add unmatched faces.

        Global closest-pair assignment guarantees every body box claims the face sitting at
        its own top-center head first, preventing front-row faces from stealing back-row boxes
        in tiered group photos.
        """
        if not face_boxes:
            return body_boxes

        # Build all valid (distance, face_idx, body_idx) edges and match closest pairs first
        edges: list[tuple[float, int, int]] = []
        for f_idx, face in enumerate(face_boxes):
            for b_idx, body in enumerate(body_boxes):
                dist = PeopleCounter._face_belongs_to_body_head(face, body)
                if dist is not None:
                    edges.append((dist, f_idx, b_idx))

        edges.sort(key=lambda item: item[0])

        matched_faces: set[int] = set()
        claimed_bodies: set[int] = set()
        for _dist, f_idx, b_idx in edges:
            if f_idx in matched_faces or b_idx in claimed_bodies:
                continue
            matched_faces.add(f_idx)
            claimed_bodies.add(b_idx)

        added_face_people: list[_RawBox] = []
        for f_idx, face in enumerate(face_boxes):
            if f_idx in matched_faces:
                continue

            # Extra safety guard: do not add an amber face box if it sits right on the exact
            # top-center head of any existing body box (prevents double-boxing the same head).
            duplicate_head = False
            for body in body_boxes:
                if body.width <= 0 or body.height <= 0:
                    continue
                same_top = abs(face.y1 - body.y1) <= max(10.0, face.height * 0.65)
                same_col = abs(face.cx - body.cx) <= max(10.0, body.width * 0.28)
                _, containment, _ = _box_iou_and_containment(body, face)
                if same_top and same_col and containment >= 0.75:
                    duplicate_head = True
                    break
            if duplicate_head:
                continue

            pad_x = face.width * 0.25
            pad_top = face.height * 0.22
            pad_bottom = face.height * 0.35
            added_face_people.append(
                _RawBox(
                    x1=max(0.0, face.x1 - pad_x),
                    y1=max(0.0, face.y1 - pad_top),
                    x2=min(float(img_width), face.x2 + pad_x),
                    y2=min(float(img_height), face.y2 + pad_bottom),
                    confidence=face.confidence,
                    source="face",
                )
            )

        return body_boxes + added_face_people

    def count_people(
        self,
        image: Image.Image,
        confidence: float = DEFAULT_CONFIDENCE,
        mode: str = "auto",
        include_annotated_image: bool = True,
    ) -> CountResult:
        """Detect and count people in a single PIL image."""
        normalized_mode = mode if mode in VALID_MODES else "auto"
        normalized = ImageOps.exif_transpose(image).convert("RGB")
        width, height = normalized.size

        start = time.perf_counter()

        # Pass 1: Fast native-scale pass (640px) — ideal for close-ups, selfies & live video
        boxes_640 = self._predict_boxes(
            normalized,
            confidence=confidence,
            imgsz=NATIVE_IMGSZ,
            source="global_640",
            max_det=500,
        )

        if normalized_mode == "live":
            body_boxes = self._merge_body_boxes(boxes_640, height)
            tiling_used = False
            strategy = "Camera trực tiếp (640px)"
        else:
            # Pass 2: Conditional high-res pass (1280px) — ideal for medium/distant scenes
            use_highres = self._needs_highres_pass(boxes_640, height, normalized_mode)
            if use_highres:
                boxes_1280 = self._predict_boxes(
                    normalized,
                    confidence=confidence,
                    imgsz=HIGHRES_IMGSZ,
                    source="global_1280",
                    max_det=500,
                )
                # Keep large close-up foreground boxes from 640px + all high-res 1280px boxes
                large_640 = [b for b in boxes_640 if b.height >= height * 0.42]
                global_merged = self._merge_body_boxes(large_640 + boxes_1280, height)
                strategy = "Đa tỉ lệ (640px + 1280px)"
            else:
                global_merged = self._merge_body_boxes(boxes_640, height)
                strategy = "Cận cảnh (640px)"

            # Pass 3: Adaptive 2x2 overlapping tiling for dense crowds
            tiling_used = self._should_use_tiling(global_merged, height, normalized_mode)
            if tiling_used:
                tile_boxes = self._run_tiled_pass(normalized, confidence=confidence)
                body_boxes = self._merge_body_boxes(global_merged + tile_boxes, height)
                strategy = "Đám đông (1280px + Chia ô 2×2)"
            else:
                body_boxes = global_merged

        # Pass 4: YuNet Face-Body 1-to-1 Fusion (uses upscaled 2x2 tiles on dense crowds)
        face_boxes = self._detect_faces(normalized, dense_crowd=tiling_used, confidence=confidence)
        final_boxes = self._fuse_unmatched_faces(body_boxes, face_boxes, width, height)
        if len(final_boxes) > len(body_boxes):
            strategy += " + Tiled Face Fusion" if tiling_used else " + Face Fusion"

        elapsed_ms = (time.perf_counter() - start) * 1000.0

        # Sort left-to-right so numbered labels are easy to follow visually
        final_boxes.sort(key=lambda b: (b.x1, b.y1))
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
                source="face" if b.source == "face" else "body",
            )
            for idx, b in enumerate(final_boxes, start=1)
        ]

        if include_annotated_image:
            annotated = self._draw_annotations(normalized, detections)
            data_url = self._encode_jpeg_data_url(annotated)
        else:
            data_url = ""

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
            strategy_used=strategy,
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

        body_color = (229, 213, 195)  # Warm ivory-sand for YOLO body detections
        face_color = (200, 135, 84)   # Warm bronze for face-fusion detections
        text_bg = (15, 13, 12)        # Deep espresso badge
        text_fg = (243, 239, 233)

        for det in detections:
            x1, y1, x2, y2 = det.bbox
            color = face_color if det.source == "face" else body_color
            draw.rectangle([x1, y1, x2, y2], outline=color, width=line_width)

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
