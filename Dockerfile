FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MODEL_PATH=/app/models/yolo11m.pt \
    YOLO_CONFIG_DIR=/tmp/Ultralytics

WORKDIR /app

# Minimal system libraries required by OpenCV/Ultralytics on Debian slim
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

# Install CPU-only PyTorch first to keep the Docker image small and fast to build
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir \
       torch torchvision --index-url https://download.pytorch.org/whl/cpu \
    && pip install --no-cache-dir -r requirements.txt

# Pre-download pretrained YOLO11m weights so container works offline at demo time
RUN mkdir -p /app/models \
    && python -c "from ultralytics import YOLO; YOLO('/app/models/yolo11m.pt')"

COPY app ./app

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
