# BÁO CÁO ĐỒ ÁN CUỐI KỲ MÔN SE005
## Đề tài: Ứng dụng Web Đếm Người Trong Ảnh (People Counting)

- **Môn học:** SE005 — Giới thiệu ngành Kỹ thuật phần mềm
- **Đề tài lựa chọn:** #8 — People counting (*Crowd photo → Number of people detected*)
- **Thành viên nhóm:**
  - Nguyễn Anh Khoa — `26520919`
  - Trần Ngọc Quốc Khánh — `26520890`
  - Lê Gia Phúc — `26521617`
  - Phùng Hải Đăng — `26520257`
- **Link GitHub Repository:** `<Điền link GitHub sau khi push code tại đây>`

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
- **Mô hình sử dụng:** **YOLOv8n** (`yolov8n.pt`, ~6.2 MB) từ thư viện `ultralytics`, là mô hình nhận diện đối tượng đã huấn luyện sẵn (*pretrained*) trên bộ dữ liệu COCO (80 lớp đối tượng).
- **Cách ứng dụng dùng mô hình:** Gọi `model.predict(source=image, classes=[0], conf=confidence)` để chỉ giữ lại lớp `0` (`person`), loại bỏ hoàn toàn các đối tượng khác như balo, ghế, cây cối hay xe cộ. Số lượng bounding box trả về chính là số người đếm được.
- **Lý do chọn:** Chạy hoàn toàn cục bộ trên CPU (không phụ thuộc API key bên ngoài hay kết nối mạng khi demo), tốc độ nhanh (~170 ms/ảnh sau khi nạp model), dễ giải thích và dễ đóng gói vào Docker.

---

## 4. Kết quả kiểm thử thực tế (3 Test Cases)

Ứng dụng được kiểm thử bằng script thực tế (`scripts/run_test_cases.py`) chạy trên mô hình **YOLOv8n** với ngưỡng mặc định `confidence = 0.25` (trên CPU) cùng bộ kiểm thử tự động `pytest` (`tests/test_api.py`).

| Case | Tệp ảnh đầu vào | Mô tả tình huống | Kết quả kỳ vọng | Kết quả thực tế | Độ tin cậy (min – max) | Thời gian chạy | Nhận xét |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **1** | `test_images/case1_small_group.jpg` *(1344×756)* | 4 sinh viên đứng rõ nét, tách biệt ngoài sân trường | **4** | **4** | 89.1% – 93.2% | 576.6 ms *(lần đầu nạp graph)* | Chính xác 4/4 người, độ tin cậy rất cao, không bị nhầm balo. |
| **2** | `test_images/case2_crowd_plaza.jpg` *(1344×756)* | Quảng trường 13 người ở nhiều khoảng cách (có người ngồi bậc thang và 2 người đi chồng nhau) | **13** | **13** | 40.6% – 88.0% | 171.8 ms | Chính xác 13/13 người; 2 người ngồi xa (`#8: 55%`, `#9: 41%`) và người bị che khuất (`#11: 59%`) vẫn được phát hiện tốt ở ngưỡng 0.25. |
| **3** | `test_images/case3_empty_lobby.jpg` *(1344×756)* | Sảnh tòa nhà trống hoàn toàn với ghế gỗ, chậu cây, cửa kính | **0** | **0** | — | 163.8 ms | Chính xác 0/0, không phát sinh dương tính giả (*false positive*). |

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
- **Gợi ý ban đầu của AI:** Cài trực tiếp `pip install ultralytics` trong `Dockerfile` và dùng `cv2.rectangle` / `cv2.putText` của OpenCV để vẽ khung lên ảnh.
- **Kiểm chứng và chỉnh sửa thực tế:**
  1. Trong Linux container mặc định, `pip install ultralytics` kéo theo bản PyTorch kèm thư viện CUDA rất nặng (~2.5 GB) dù ứng dụng chỉ chạy suy luận CPU. Nhóm đã chỉnh `Dockerfile` để cài trước **PyTorch CPU wheel** (`--index-url https://download.pytorch.org/whl/cpu`), giúp giảm đáng kể dung lượng Docker image và thời gian build.
  2. Thay vì vẽ khung trực tiếp bằng OpenCV, nhóm dùng **Pillow (`ImageDraw`)** kết hợp `ImageOps.exif_transpose()` để tự động sửa lỗi ảnh chụp điện thoại bị xoay ngang theo metadata EXIF, đồng thời sắp xếp các khung từ trái sang phải (`#1, #2, ...`) để dễ kiểm tra trực quan khi trình bày.

---

## 6. Phân công và đóng góp của từng thành viên

| STT | Họ và tên | MSSV | Vai trò & Công việc đảm nhận | Mức độ đóng góp |
| :-: | :--- | :--- | :--- | :---: |
| 1 | Nguyễn Anh Khoa | 26520919 | Phân tích bài toán, đặc tả yêu cầu Input/Output, thiết kế luồng hệ thống và tích hợp mô hình pretrained YOLOv8n (`app/detector.py`). | 25% |
| 2 | Trần Ngọc Quốc Khánh | 26520890 | Xây dựng Backend API với FastAPI (`app/main.py`), kiểm tra hợp lệ dữ liệu đầu vào và chuẩn hóa ảnh EXIF. | 25% |
| 3 | Lê Gia Phúc | 26521617 | Thiết kế và lập trình giao diện Web 1 màn hình (`index.html`, `style.css`, `app.js`) và chức năng xem ảnh Có khung / Ảnh gốc. | 25% |
| 4 | Phùng Hải Đăng | 26520257 | Cấu hình Docker (`Dockerfile`, `docker-compose.yml`), chuẩn bị 3 ảnh test, viết bộ kiểm thử `pytest`, báo cáo (`REPORT.md`, `README.md`) và slide thuyết trình. | 25% |
