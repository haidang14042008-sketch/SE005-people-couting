"""Run the PeopleCounter model on the 3 test images and save annotated results."""

from __future__ import annotations

import base64
import json
from pathlib import Path

from PIL import Image

from app.detector import PeopleCounter

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TEST_IMAGES_DIR = PROJECT_ROOT / "test_images"
RESULTS_DIR = PROJECT_ROOT / "test_results"


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    counter = PeopleCounter()
    counter.warmup()

    summary = []
    for img_path in sorted(TEST_IMAGES_DIR.glob("case*.*")):
        with Image.open(img_path) as img:
            result = counter.count_people(img, confidence=0.30, mode="auto")

        header, encoded = result.annotated_image_data_url.split(",", 1)
        out_path = RESULTS_DIR / f"{img_path.stem}_annotated.jpg"
        out_path.write_bytes(base64.b64decode(encoded))

        confs = [round(d.confidence, 3) for d in result.detections]
        entry = {
            "file": img_path.name,
            "image_size": f"{result.image_width}x{result.image_height}",
            "model": result.model_name,
            "tiling_used": result.tiling_used,
            "actual_count": result.count,
            "inference_ms": result.inference_ms,
            "confidence_threshold": result.confidence_threshold,
            "min_conf": min(confs) if confs else None,
            "max_conf": max(confs) if confs else None,
            "annotated_output": str(out_path.relative_to(PROJECT_ROOT)),
        }
        summary.append(entry)
        print(json.dumps(entry, ensure_ascii=False))

    (RESULTS_DIR / "summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
