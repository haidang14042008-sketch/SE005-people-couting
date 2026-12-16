"""AI inference module for people counting using pretrained YOLOv8n."""

from __future__ import annotations

import base64
import io
import os
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont, ImageOps
from ultralytics import YOLO

PERSON_CLASS_ID = 0  # COCO dataset class index for "person"
_LOCAL_MODEL = Path(__file__).resolve().parent.parent / "models" / "yolov8n.pt"
DEFAULT_MODEL_NAME = os.getenv(
    "MODEL_PATH",
    str(_LOCAL_MODEL) if _LOCAL_MODEL.exists() else "yolov8n.pt",
)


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


class PeopleCounter:
    """Wraps a pretrained YOLO object detector filtered strictly to class 'person'."""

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

    def count_people(self, image: Image.Image, confidence: float = 0.25) -> CountResult:
        """Detect and count people in a single PIL image."""
        normalized = ImageOps.exif_transpose(image).convert("RGB")
        width, height = normalized.size

        start = time.perf_counter()
        results = self.model.predict(
            source=normalized,
            classes=[PERSON_CLASS_ID],
            conf=confidence,
            verbose=False,
        )
        elapsed_ms = (time.perf_counter() - start) * 1000.0

        detections: list[Detection] = []
        boxes = results[0].boxes if results else None
        if boxes is not None and len(boxes) > 0:
            xyxy_list = boxes.xyxy.tolist()
            conf_list = boxes.conf.tolist()
            # Sort left-to-right so numbered labels are easy to follow visually
            paired = sorted(zip(xyxy_list, conf_list), key=lambda item: (item[0][0], item[0][1]))
            for idx, (coords, conf) in enumerate(paired, start=1):
                bbox = [int(round(c)) for c in coords]
                detections.append(Detection(index=idx, confidence=float(conf), bbox=bbox))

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
        )

    @staticmethod
    def _draw_annotations(image: Image.Image, detections: list[Detection]) -> Image.Image:
        annotated = image.copy()
        draw = ImageDraw.Draw(annotated)
        line_width = max(2, min(image.width, image.height) // 240)
        font_size = max(13, min(image.width, image.height) // 36)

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

            label = f"#{det.index} {int(round(det.confidence * 100))}%"
            text_bbox = draw.textbbox((0, 0), label, font=font)
            tw = text_bbox[2] - text_bbox[0]
            th = text_bbox[3] - text_bbox[1]
            pad_x, pad_y = 5, 3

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
