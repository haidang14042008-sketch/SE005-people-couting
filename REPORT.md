# BÁO CÁO ĐỒ ÁN CUỐI KỲ MÔN SE005
## Đề tài: Ứng dụng Web Đếm Người Trong Ảnh (People Counting)

- **Môn học:** SE005 — Giới thiệu ngành Kỹ thuật phần mềm
- **Đề tài lựa chọn:** #8 — People counting (*Crowd photo → Number of people detected*)
- **Thành viên nhóm:**
  - Nguyễn Anh Khoa — `26520919`
  - Trần Ngọc Quốc Khánh — `26520890`
  - Lê Gia Phúc — `26521617`
  - Phùng Hải Đăng — `26520257`
- **Link GitHub Repository:** https://github.com/haidang14042008-sketch/SE005-people-couting

---

## 1. Bài toán và Người dùng mục tiêu (Problem & Intended User)

### 1.1. Mô tả bài toán
Trong các hoạt động thực tế như quản lý sự kiện sinh viên, theo dõi lưu lượng người tại sảnh trường học, thư viện, hội trường hoặc khu vực công cộng, việc ước lượng số người có mặt thường phải làm thủ công bằng mắt thường. Cách làm này tốn thời gian và dễ sai sót khi có nhiều người đứng ở nhiều khoảng cách khác nhau hoặc bị che khuất một phần.

Đồ án xây dựng một ứng dụng web AI nhỏ gọn cho phép người dùng tải lên một bức ảnh bất kỳ và nhận ngay tổng số người xuất hiện trong ảnh kèm ảnh minh họa có đánh khung từng người.

### 1.2. Người dùng mục tiêu
- Ban tổ chức sự kiện / câu lạc bộ sinh viên cần thống kê nhanh số người tham dự từ ảnh chụp.
- Nhân viên quản lý không gian (thư viện, phòng tự học, sảnh tòa nhà) cần kiểm tra mật độ người tại một thời điểm.

---

## 2. Yêu cầu chính, Đầu vào và Đầu ra (Requirements, Input & Output)

### 2.1. Yêu cầu chức năng
1. Cho phép người dùng tải lên 1 ảnh (kéo-thả hoặc chọn tệp từ máy) định dạng `JPG`, `PNG`, `WEBP` hoặc `BMP` (tối đa 15 MB).
2. Cho phép điều chỉnh ngưỡng tin cậy (`confidence threshold`, mặc định `0.25`) và bấm một nút duy nhất **Đếm người (Count People)** để chạy mô hình.
3. Hiển thị rõ ràng:
   - Tổng số người đếm được (số nguyên).
   - Ảnh đã vẽ khung đánh số `#1, #2, ...` kèm độ tin cậy `%`, có nút chuyển nhanh giữa **Có khung** và **Ảnh gốc**.
   - Bảng chi tiết các đối tượng được phát hiện và thời gian suy luận.
4. Xử lý lỗi đầu vào cơ bản (từ chối tệp không phải ảnh, tệp rỗng, tệp vượt quá 15 MB, hoặc ngưỡng confidence không hợp lệ).
5. Đóng gói bằng Docker để chạy ổn định trên máy local với một câu lệnh duy nhất.

### 2.2. Đặc tả Input / Output
- **Input:**
  - `file`: 1 tệp ảnh chụp nhóm người hoặc đám đông.
  - `confidence`: số thực trong khoảng `[0.05, 0.95]` (mặc định `0.25`).
- **Output (JSON từ `POST /api/count` và hiển thị trên UI):**
  - `count`: tổng số người phát hiện được (`int`).
  - `annotated_image`: ảnh kết quả dạng Base64 Data URL đã vẽ khung và số thứ tự từng người.
  - `detections`: danh sách đối tượng gồm `id`, `label: "person"`, `confidence`, `bbox: [x1, y1, x2, y2]`.
  - `inference_ms`: thời gian suy luận của mô hình (mili-giây).

---

## 3. Thiết kế hệ thống & Mô hình AI (Design & AI Flow)

Ứng dụng được thiết kế theo nguyên tắc **One screen. One action. One result.** với kiến trúc tách biệt rõ ràng giữa giao diện người dùng (Frontend), máy chủ API (Backend) và mô-đun AI (Detector):

```mermaid
flowchart LR
    A[1. Input<br/>Người dùng chọn 1 ảnh<br/>+ ngưỡng confidence] --> B[2. Web UI<br/>HTML / CSS / JS<br/>gửi POST /api/count]
    B --> C[3. FastAPI Backend<br/>Kiểm tra định dạng & dung lượng<br/>Chuẩn hóa xoay EXIF]
    C --> D[4. AI Model<br/>Pretrained YOLOv8n<br/>predict với classes=0 'person']
    D --> E[5. Post-processing<br/>Đếm số khung + sắp xếp trái→phải<br/>Vẽ khung & nhãn bằng Pillow]
    E --> F[6. Output<br/>Hiển thị tổng số người<br/>+ ảnh đánh dấu khung]
```

### Giải thích phần AI Model (đúng phạm vi môn SE005)
- **Mô hình sử dụng:** **YOLO11m** (`yolo11m.pt`, ~38.8 MB) kết hợp bộ phát hiện khuôn mặt nhẹ **OpenCV YuNet** (`face_detection_yunet_2023mar.onnx`, ~227 KB).
- **Cách ứng dụng dùng mô hình (4 bước thích ứng):**
  1. Quét nhanh ở tỉ lệ gốc **`640px`** (tối ưu vùng cảm thụ cho ảnh selfie/chân dung cận cảnh).
  2. Tự động kích hoạt **`1280px`** khi ảnh có người ở xa hoặc nhiều người, và gộp đa tỉ lệ (`iou=0.60`).
  3. Với đám đông dày (`≥ 15` người), tự động chạy thêm **quét chia ô 2×2 chồng lấp**.
  4. **YuNet Face-Body Fusion (ghép 1-1):** bất kỳ khuôn mặt tin cậy cao (`≥ 75%`) nào chưa khớp với khung cơ thể YOLO (do bị che thân sau vai người khác hoặc cắt mép khung hình) sẽ được bổ sung thành một người riêng biệt.
- **Lý do tối ưu qua nhiều vòng kiểm thử:** Bản đầu (`yolov8n @ 640px`) bỏ sót đám đông; bản thử thứ hai (ép cứng `1280px`) lại làm giảm độ tin cậy trên ảnh selfie cận cảnh do vật thể lớn vượt vùng cảm thụ. Kiến trúc **Đa tỉ lệ thích ứng + Face Fusion** giải quyết trọn vẹn cả ảnh selfie cận cảnh lẫn đám đông dày ở cùng một ngưỡng mặc định `0.30`.

---

## 4. Kết quả kiểm thử thực tế (4 Test Cases — Confidence cố định = 0.30)

Ứng dụng được kiểm thử bằng script thực tế (`scripts/run_test_cases.py`) chạy trên **YOLO11m Đa tỉ lệ (`640px`/`1280px` + Auto Tiling) + YuNet Face Fusion** cùng bộ kiểm thử tự động `pytest` (`tests/test_api.py`).

| Case | Tệp ảnh đầu vào | Mô tả tình huống | Kỳ vọng | YOLOv8n cũ (640px) | YOLO11m Đa tỉ lệ + Face Fusion | Độ tin cậy (min – max) | Nhận xét |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **1** | `test_images/case1_small_group.jpg` | 4 sinh viên đứng rõ nét, tách biệt ngoài sân trường | **4** | 4 | **4** *(Cận cảnh 640px)* | 85.3% – 93.1% | Chính xác 4/4 người, chạy nhanh (~1.2s), không nhầm balo. |
| **2** | `test_images/case2_crowd_plaza.jpg` | Quảng trường 13 người (người ngồi xa + 2 người chồng nhau) | **13** | 13 *(min 40.6%)* | **13** *(Đa tỉ lệ)* | **86.4% – 92.1%** | Toàn bộ 13 người đều đạt >86% tin cậy — không cần chỉnh ngưỡng tay. |
| **3** | `test_images/case3_empty_lobby.jpg` | Sảnh tòa nhà trống hoàn toàn (ghế gỗ, cây cảnh, cửa kính) | **0** | 0 | **0** | — | Chính xác 0/0, 0 dương tính giả từ cả YOLO và YuNet. |
| **4** | `test_images/case4_dense_crowd.jpg` | Đám đông lễ hội ngoài trời rất dày, che khuất nhiều lớp | **~25–30+** | 14–15 | **25** *(Chia ô + Face Fusion)* | 35.0% – 92.9% | Tăng +67% so với YOLOv8n; YuNet bắt thêm được người chỉ ló đầu sau vai. |

### Kiểm thử tự động API (`pytest -v`)
- Kiểm tra `GET /health` trả về `200 OK` và tên model.
- Kiểm tra `GET /` phục vụ giao diện web thành công.
- Kiểm tra từ chối tệp không phải ảnh (`notes.txt` → HTTP `400`).
- Kiểm tra từ chối ngưỡng `confidence` ngoài phạm vi (`1.5` → HTTP `400`).
- Kiểm tra ảnh trắng hoàn toàn trả về `count = 0`.
- Kiểm tra API `/api/count` chạy thành công trên toàn bộ 3 ảnh mẫu trong `test_images/`.

---

## 5. Kiến thức tự học & Gợi ý của AI đã kiểm chứng/chỉnh sửa

### 5.1. Một kiến thức tự tìm hiểu (Independent Learning)
- **Đóng gói ứng dụng AI chạy offline bằng Docker:** Tìm hiểu cách viết `Dockerfile` tối ưu layer cache (copy `requirements.txt` trước khi copy mã nguồn `app/`), cấu hình biến môi trường `MODEL_PATH`, và tải sẵn trọng số `yolov8n.pt` ngay trong bước `docker build`. Nhờ đó, khi chạy `docker compose up`, ứng dụng khởi động ngay mà không phải tải lại model từ Internet.

### 5.2. Một gợi ý của AI đã kiểm chứng và chỉnh sửa
- **Gợi ý ban đầu của AI:** Dùng mô hình nhỏ `yolov8n.pt` ở `640px` (hoặc ép cố định `1280px` cho mọi ảnh).
- **Kiểm chứng thực tế & chỉnh sửa:**
  1. `yolov8n.pt (640px)` bỏ sót nhiều người trên đám đông dày (`14–15` người ở Case 4); ngược lại, ép cố định `1280px` lại làm lệch vùng cảm thụ của YOLO trên ảnh selfie cận cảnh (khiến người ở sát mép khung tụt tin cậy từ `87.5%` xuống `11.3%` và bị bỏ sót).
  2. Nhóm đã sửa sang kiến trúc **Đa tỉ lệ thích ứng (`640px` cho ảnh cận cảnh, `1280px` + chia ô `2×2` cho đám đông)** kết hợp **YuNet Face Fusion** ghép khuôn mặt 1-1 để không bỏ sót người chỉ lộ đầu/mặt — giúp đếm chính xác cả ảnh selfie 3 người lẫn đám đông dày (`25` người) ở cùng một ngưỡng cố định `0.30`.
  3. Trong `Dockerfile`, cài trước **PyTorch CPU wheel** và tải sẵn cả trọng số `yolo11m.pt` lẫn `face_detection_yunet_2023mar.onnx` lúc build để chạy offline gọn nhẹ.

---

## 6. Phân công và đóng góp của từng thành viên

| STT | Họ và tên | MSSV | Vai trò & Công việc đảm nhận | Mức độ đóng góp |
| :-: | :--- | :--- | :--- | :---: |
| 1 | Nguyễn Anh Khoa | 26520919 | Phân tích bài toán, đặc tả yêu cầu Input/Output, thiết kế luồng hệ thống và tích hợp mô hình pretrained YOLOv8n (`app/detector.py`). | 25% |
| 2 | Trần Ngọc Quốc Khánh | 26520890 | Xây dựng Backend API với FastAPI (`app/main.py`), kiểm tra hợp lệ dữ liệu đầu vào và chuẩn hóa ảnh EXIF. | 25% |
| 3 | Lê Gia Phúc | 26521617 | Thiết kế và lập trình giao diện Web 1 màn hình (`index.html`, `style.css`, `app.js`) và chức năng xem ảnh Có khung / Ảnh gốc. | 25% |
| 4 | Phùng Hải Đăng | 26520257 | Cấu hình Docker (`Dockerfile`, `docker-compose.yml`), chuẩn bị 3 ảnh test, viết bộ kiểm thử `pytest`, báo cáo (`REPORT.md`, `README.md`) và slide thuyết trình. | 25% |
