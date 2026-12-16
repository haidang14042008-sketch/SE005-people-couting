"""FastAPI web application for SE005 People Counting project."""

from __future__ import annotations

import io
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image, UnidentifiedImageError

from app.detector import DEFAULT_CONFIDENCE, VALID_MODES, PeopleCounter

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
MAX_FILE_SIZE_BYTES = 15 * 1024 * 1024  # 15 MB
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}

counter = PeopleCounter()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    counter.warmup()
    yield


app = FastAPI(
    title="SE005 People Counting App",
    description="Upload a crowd photo and count the number of people detected using pretrained YOLO11m.",
    version="2.0.0",
    lifespan=lifespan,
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
async def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "model": Path(counter.model_path).name}


@app.post("/api/count")
async def count_people_endpoint(
    file: UploadFile = File(...),
    confidence: float = Form(DEFAULT_CONFIDENCE),
    mode: str = Form("auto"),
    include_image: bool = Form(True),
) -> dict:
    if not (0.05 <= confidence <= 0.95):
        raise HTTPException(
            status_code=400,
            detail="Confidence threshold must be between 0.05 and 0.95.",
        )

    if mode not in VALID_MODES:
        raise HTTPException(
            status_code=400,
            detail="Mode must be one of: auto, standard, crowd, live.",
        )

    filename = (file.filename or "").lower()
    suffix = Path(filename).suffix
    if file.content_type and not file.content_type.startswith("image/"):
        if suffix not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail="Please upload a valid image file (JPG, PNG, WEBP, BMP).",
            )

    raw_bytes = await file.read()
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(raw_bytes) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=413,
            detail="Image exceeds the 15 MB size limit.",
        )

    try:
        image = Image.open(io.BytesIO(raw_bytes))
        image.load()
    except (UnidentifiedImageError, OSError) as exc:
        raise HTTPException(
            status_code=400,
            detail="Could not decode image. Please upload a valid photo.",
        ) from exc

    result = counter.count_people(
        image=image,
        confidence=confidence,
        mode=mode,
        include_annotated_image=include_image,
    )
    return {
        "count": result.count,
        "model": result.model_name,
        "confidence_threshold": result.confidence_threshold,
        "mode": result.mode_requested,
        "tiling_used": result.tiling_used,
        "strategy": result.strategy_used,
        "inference_ms": result.inference_ms,
        "image_size": {"width": result.image_width, "height": result.image_height},
        "detections": [det.to_dict() for det in result.detections],
        "annotated_image": result.annotated_image_data_url,
    }
