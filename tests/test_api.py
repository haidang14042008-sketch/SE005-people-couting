"""Automated API tests for the SE005 People Counting web app."""

from __future__ import annotations

import io
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image

from app.detector import PeopleCounter, _RawBox
from app.main import app

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TEST_IMAGES_DIR = PROJECT_ROOT / "test_images"


def test_health_endpoint() -> None:
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert "model" in body


def test_homepage_served() -> None:
    with TestClient(app) as client:
        response = client.get("/")
    assert response.status_code == 200
    assert "People Counting" in response.text


def test_rejects_non_image_file() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/api/count",
            files={"file": ("notes.txt", b"hello world", "text/plain")},
        )
    assert response.status_code == 400


def test_rejects_invalid_confidence() -> None:
    img = Image.new("RGB", (64, 64), color=(240, 240, 240))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)

    with TestClient(app) as client:
        response = client.post(
            "/api/count",
            files={"file": ("blank.png", buf.getvalue(), "image/png")},
            data={"confidence": "1.5"},
        )
    assert response.status_code == 400


def test_rejects_invalid_mode() -> None:
    img = Image.new("RGB", (64, 64), color=(240, 240, 240))
    buf = io.BytesIO()
    img.save(buf, format="PNG")

    with TestClient(app) as client:
        response = client.post(
            "/api/count",
            files={"file": ("blank.png", buf.getvalue(), "image/png")},
            data={"confidence": "0.30", "mode": "invalid_mode"},
        )
    assert response.status_code == 400


def test_count_on_blank_image_returns_zero() -> None:
    img = Image.new("RGB", (320, 240), color=(235, 240, 245))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")

    with TestClient(app) as client:
        response = client.post(
            "/api/count",
            files={"file": ("blank.jpg", buf.getvalue(), "image/jpeg")},
            data={"confidence": "0.30", "mode": "auto"},
        )
    assert response.status_code == 200
    body = response.json()
    assert body["count"] == 0
    assert body["tiling_used"] is False
    assert body["detections"] == []
    assert body["annotated_image"].startswith("data:image/jpeg;base64,")


def test_count_on_bundled_test_images() -> None:
    images = sorted(TEST_IMAGES_DIR.glob("case*.*"))
    assert len(images) >= 3, "Expected at least 3 bundled test images in test_images/"

    with TestClient(app) as client:
        for img_path in images:
            mime = "image/jpeg" if img_path.suffix.lower() in {".jpg", ".jpeg"} else "image/png"
            with img_path.open("rb") as f:
                response = client.post(
                    "/api/count",
                    files={"file": (img_path.name, f.read(), mime)},
                    data={"confidence": "0.30", "mode": "auto"},
                )
            assert response.status_code == 200, f"Failed on {img_path.name}: {response.text}"
            body = response.json()
            assert isinstance(body["count"], int)
            assert body["count"] >= 0
            assert isinstance(body["tiling_used"], bool)
            assert len(body["detections"]) == body["count"]


def test_suppresses_seated_upper_and_full_body_duplicate() -> None:
    """Upper-body (above table) + full-body (including legs under table) of same person -> 1 box."""
    full_body = _RawBox(x1=100, y1=200, x2=180, y2=420, confidence=0.72, source="global_1280")
    upper_body = _RawBox(x1=104, y1=202, x2=176, y2=310, confidence=0.67, source="global_1280")
    merged = PeopleCounter._merge_body_boxes([full_body, upper_body], img_height=720)
    assert len(merged) == 1


def test_preserves_child_in_front_of_adult() -> None:
    """A child standing in front of an adult (lower head y1) must NOT be suppressed."""
    adult = _RawBox(x1=200, y1=50, x2=480, y2=680, confidence=0.88, source="global_640")
    child = _RawBox(x1=240, y1=260, x2=440, y2=670, confidence=0.82, source="global_640")
    merged = PeopleCounter._merge_body_boxes([adult, child], img_height=720)
    assert len(merged) == 2


def test_tiered_stage_rows_no_face_stealing() -> None:
    """Front-row face in lower half of back-row body box must NOT steal back-row's box."""
    back_row_body = _RawBox(x1=200, y1=100, x2=270, y2=320, confidence=0.78, source="global_1280")
    back_row_face = _RawBox(x1=220, y1=108, x2=252, y2=145, confidence=0.80, source="face")
    # Front-row person stands right in front of back_row_body (face at y=220..260 -> ~60% down)
    front_row_face = _RawBox(x1=218, y1=220, x2=254, y2=260, confidence=0.95, source="face")

    fused = PeopleCounter._fuse_unmatched_faces(
        body_boxes=[back_row_body],
        face_boxes=[front_row_face, back_row_face],
        img_width=1280,
        img_height=720,
    )
    # Exactly 2 people: back_row_body matched to back_row_face + front_row_face added as 1 face box
    assert len(fused) == 2
    assert sum(1 for b in fused if b.source == "face") == 1
    added_face = next(b for b in fused if b.source == "face")
    assert added_face.cy > 200  # Must be the front-row person, NOT a duplicate on back_row_body's head!


def test_live_camera_mode_fast_without_image() -> None:
    img_path = TEST_IMAGES_DIR / "case1_small_group.jpg"
    with TestClient(app) as client:
        with img_path.open("rb") as f:
            response = client.post(
                "/api/count",
                files={"file": (img_path.name, f.read(), "image/jpeg")},
                data={"confidence": "0.30", "mode": "live", "include_image": "false"},
            )
    assert response.status_code == 200
    body = response.json()
    assert body["count"] == 4
    assert body["tiling_used"] is False
    assert body["annotated_image"] == ""
    assert len(body["detections"]) == 4
