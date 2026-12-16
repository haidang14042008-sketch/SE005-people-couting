"""Automated API tests for the SE005 People Counting web app."""

from __future__ import annotations

import io
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image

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
