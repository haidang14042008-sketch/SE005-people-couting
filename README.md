# SE005 Final Project — People Counting Web App

Ứng dụng web AI tối giản (*One screen. One action. One result.*) cho đồ án cuối kỳ môn **SE005 — Giới thiệu ngành Kỹ thuật phần mềm**: tải lên một ảnh chụp nhóm người hoặc đám đông, chạy mô hình nhận diện đối tượng đã huấn luyện sẵn (**YOLO11m** ở độ phân giải `1280px` + tự động quét chia ô `2×2` cho đám đông dày), và hiển thị tổng số người phát hiện được cùng ảnh có khung đánh số.

---

## 1. Tổng quan luồng hoạt động (Input → Model → Output)

```mermaid
flowchart LR
    U[Người dùng] -->|Tải 1 ảnh + chọn chế độ Auto/Crowd| FE[Giao diện Web<br/>HTML / CSS / JS]
    FE -->|POST /api/count| API[FastAPI Backend]
    API -->|Chuẩn hóa ảnh EXIF| AI[Pretrained YOLO11m<br/>1280px + Auto Tiling 2x2<br/>lọc class 'person']
    AI -->|NMS + Số người + Ảnh vẽ khung| API
    API -->|JSON response| FE
    FE -->|Hiển thị số lượng & ảnh kết quả| U
```

- **Input:** 1 tệp ảnh (`JPG`, `PNG`, `WEBP`, `BMP`, tối đa 15 MB) **hoặc luồng Camera trực tiếp** (webcam máy tính / camera điện thoại trước & sau) + chế độ nhận diện (`auto` / `standard` / `crowd` / `live`) và ngưỡng tin cậy mặc định `0.30`.
- **AI Model:** `yolo11m.pt` (Ultralytics YOLO11 medium, huấn luyện sẵn trên tập dữ liệu COCO) kết hợp **đa tỉ lệ thích ứng (`640px` cho ảnh cận cảnh/selfie, `1280px` + quét chia ô `2×2` cho đám đông)** và **YuNet Face Fusion** (`face_detection_yunet_2023mar.onnx`, 227 KB) để bổ sung người chỉ lộ mặt/đầu khi thân bị che khuất. Chạy hoàn toàn offline trên CPU, không cần API key.
- **Output:** Tổng số người đếm được, ảnh đã vẽ khung đánh số `#1, #2, ...` kèm độ tin cậy `%`, và bảng chi tiết tọa độ.

---

## 2. Cấu trúc thư mục

```text
se005-people-counting/
├── app/
│   ├── main.py              # FastAPI server (GET /, GET /health, POST /api/count)
│   ├── detector.py          # Module suy luận YOLOv8n và vẽ bounding box bằng Pillow
│   └── static/
│       ├── index.html       # Giao diện 1 màn hình
│       ├── style.css        # Giao diện responsive
│       └── app.js           # Xử lý tải ảnh, gọi API và hiển thị kết quả
├── test_images/             # 3 ảnh test thực tế phục vụ kiểm thử và demo
│   ├── case1_small_group.jpg
│   ├── case2_crowd_plaza.jpg
│   └── case3_empty_lobby.jpg
├── scripts/
│   └── run_test_cases.py    # Script chạy hàng loạt 3 test cases và lưu ảnh kết quả
├── tests/
│   └── test_api.py          # Bộ kiểm thử tự động với pytest
├── Dockerfile               # Đóng gói ứng dụng + CPU PyTorch + trọng số YOLOv8n
├── docker-compose.yml       # Chạy ứng dụng chỉ với 1 câu lệnh
├── requirements.txt         # Danh sách thư viện Python
├── REPORT.md                # Báo cáo ngắn nộp môn SE005
├── DEMO_SCRIPT.md           # Kịch bản demo và thuyết trình
└── README.md
```

---

## 3. Chạy ứng dụng bằng Docker (Khuyên dùng)

Yêu cầu: máy đã cài và mở **Docker Desktop**.

```bash
docker compose up --build
```

Hoặc dùng trực tiếp lệnh `docker`:

```bash
docker build -t se005-people-counting .
docker run --rm -p 8000:8000 se005-people-counting
```

Sau khi container khởi động, mở trình duyệt tại: **http://localhost:8000**

---

## 4. Chạy trực tiếp trên máy (Python Local)

```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Mở trình duyệt tại: **http://localhost:8000**

---

## 5. Kết quả kiểm thử thực tế (YOLO11m · 1280px · Confidence cố định = 0.30)

| Test Case | Ảnh đầu vào | Mô tả tình huống | Kết quả kỳ vọng | YOLOv8n cũ (640px) | YOLO11m mới (1280px + Auto Tiling) | Độ tin cậy (min – max) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **Case 1** | `test_images/case1_small_group.jpg` | Nhóm 4 sinh viên đứng rõ nét ngoài sân trường | 4 | 4 | **4** *(Cận cảnh 640px)* | 85.3% – 93.1% |
| **Case 2** | `test_images/case2_crowd_plaza.jpg` | Quảng trường 13 người (đứng xa, ngồi bậc thang, 2 người chồng nhau) | 13 | 13 *(min 40.6%)* | **13** *(Đa tỉ lệ)* | **86.4% – 92.1%** |
| **Case 3** | `test_images/case3_empty_lobby.jpg` | Sảnh tòa nhà trống hoàn toàn (ghế gỗ, cây cảnh, cửa kính) | 0 | 0 | **0** | — |
| **Case 4** | `test_images/case4_dense_crowd.jpg` | Đám đông lễ hội ngoài trời rất dày, nhiều người bị che khuất | ~25–30+ | 14–15 | **25** *(Chia ô + Face Fusion)* | 35.0% – 92.9% |

Chạy lại bộ kiểm thử tự động:

```bash
pytest -v
```

Hoặc chạy lại script đánh giá 3 ảnh mẫu:

```bash
python scripts/run_test_cases.py
```

---

## 6. Tài liệu nộp môn SE005

- Báo cáo chi tiết (bài toán, yêu cầu, thiết kế, kết quả test, kiến thức tự học, gợi ý AI đã kiểm chứng, phân công nhóm): xem [REPORT.md](REPORT.md).
- Kịch bản demo và thuyết trình 5–7 phút: xem [DEMO_SCRIPT.md](DEMO_SCRIPT.md).
- Slide thuyết trình PowerPoint: [SE005_People_Counting_Presentation.pptx](SE005_People_Counting_Presentation.pptx).

---

## 7. Thành viên nhóm

| STT | Họ và tên | MSSV |
| :-: | :--- | :--- |
| 1 | Nguyễn Anh Khoa | 26520919 |
| 2 | Trần Ngọc Quốc Khánh | 26520890 |
| 3 | Lê Gia Phúc | 26521617 |
| 4 | Phùng Hải Đăng | 26520257 |
