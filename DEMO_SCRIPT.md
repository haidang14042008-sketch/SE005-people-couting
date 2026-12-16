# Kịch bản Demo & Thuyết trình cuối kỳ (SE005)

> Gợi ý phân bổ thời gian: **5–7 phút** (bám sát toàn bộ tiêu chí Slide 8: *What to Submit and Present*).

---

## 1. Giới thiệu bài toán & người dùng (30 giây)
- **Đề tài:** #8 — **People Counting** (Đếm số người trong ảnh đám đông).
- **Bài toán thực tế:** Quản lý sự kiện, ban tổ chức hội thảo, bảo vệ hoặc quản lý không gian công cộng/trường học thường cần ước lượng nhanh số lượng người trong một khu vực từ ảnh chụp camera/điện thoại mà không phải đếm thủ công từng người.
- **Thiết kế ứng dụng:** Tuân thủ nguyên tắc *One screen. One action. One result.* — một màn hình duy nhất: tải 1 ảnh → bấm **Đếm người** → xem tổng số người kèm ảnh có khung đánh số.

---

## 2. Giải thích Luồng hoạt động: Input → Model → Output (1 phút)
Chỉ trực tiếp thanh luồng ở cuối giao diện web hoặc sơ đồ trong `REPORT.md`:
1. **Input (Đầu vào):** Người dùng tải lên 1 ảnh (JPG/PNG/WEBP) và chọn ngưỡng tin cậy (`confidence`, mặc định `0.25`). Backend chuẩn hóa hướng ảnh EXIF (`ImageOps.exif_transpose`) để tránh ảnh chụp điện thoại bị xoay ngang.
2. **AI Model (Mô hình xử lý):** Sử dụng mô hình nhận diện đối tượng đã huấn luyện sẵn (**pretrained YOLOv8n** từ Ultralytics, học trên bộ dữ liệu COCO gồm 80 lớp đối tượng). Ứng dụng **lọc riêng lớp `classes=[0]` (`person`)** để chỉ đếm người và bỏ qua xe cộ, balo, ghế, cây cối…
3. **Output (Đầu ra):**
   - Tổng số người phát hiện được (số nguyên).
   - Ảnh đã vẽ khung chữ nhật (`bounding box`) được đánh số `#1, #2, ...` kèm độ tin cậy `%` để người dùng tự đối chiếu bằng mắt thường.
   - Bảng chi tiết tọa độ và thời gian suy luận (ms).

> *Lưu ý đúng phạm vi môn SE005 (Slide 3):* Trình bày rõ luồng dữ liệu, đầu vào, vai trò của pretrained model và đầu ra; không cần đi sâu vào toán học bên trong mạng nơ-ron.

---

## 3. Demo trực tiếp tính năng chính (2 phút)
Mở trình duyệt tại `http://localhost:8000` (chạy qua `docker compose up` hoặc `uvicorn`) và demo lần lượt 3 ảnh mẫu trong thư mục `test_images/`:
1. **Test case 1 — Nhóm nhỏ rõ nét (`case1_small_group.jpg`):**
   - Tải ảnh → bấm **Đếm người** → chỉ số lượng đếm được khớp hoàn toàn với 4 sinh viên trong ảnh.
   - Bấm nút chuyển **Có khung / Ảnh gốc** để giảng viên dễ so sánh.
2. **Test case 2 — Quảng trường đông người (`case2_crowd_plaza.jpg`):**
   - Tải ảnh → bấm **Đếm người** → chỉ rõ khả năng nhận diện cả người đứng xa, người ngồi trên bậc thang và người bị che khuất một phần.
   - *Điểm cộng khi demo:* Kéo thanh **Ngưỡng tin cậy (Confidence)** lên cao (ví dụ `0.60`) rồi bấm chạy lại để minh họa trực quan việc ngưỡng cao sẽ bỏ sót người ở xa/bị che khuất.
3. **Test case 3 — Sảnh trống không có người (`case3_empty_lobby.jpg`):**
   - Tải ảnh → bấm **Đếm người** → kết quả trả về `0 người`, chứng minh mô hình không bị nhận diện nhầm ghế gỗ, chậu cây hay cửa kính thành người.

---

## 4. Kiến thức tự học & Gợi ý của AI đã kiểm chứng/chỉnh sửa (1.5 phút)
*(Trả lời trực tiếp yêu cầu Slide 8: "Share one thing you learned on your own and one AI suggestion you tested or changed.")*

- **Một kiến thức nhóm tự tìm hiểu:**
  - **Đóng gói ứng dụng AI bằng Docker (`Dockerfile` + `docker-compose.yml`):** Tự tìm hiểu cách tách bước cài đặt `requirements.txt` để tận dụng Docker layer cache và tải sẵn trọng số `yolov8n.pt` ngay trong lúc build image (`RUN python -c ...`), giúp container khởi động nhanh và chạy offline ổn định trên mọi máy mà không phụ thuộc môi trường cài sẵn.
- **Một gợi ý của công cụ AI đã kiểm chứng và chỉnh sửa:**
  - **Gợi ý ban đầu của AI:** Cài `ultralytics` trực tiếp bằng `pip install ultralytics` trong Docker và dùng OpenCV để vẽ khung chữ nhật.
  - **Kiểm chứng & chỉnh sửa thực tế:**
    1. Khi cài mặc định trong Linux container, `pip` kéo theo bản PyTorch có CUDA rất nặng (~2.5 GB dù demo chạy bằng CPU) → Nhóm sửa `Dockerfile` để cài trước **PyTorch CPU wheel** (`--index-url https://download.pytorch.org/whl/cpu`), giúp giảm mạnh dung lượng image và thời gian build.
    2. Chuyển sang vẽ khung bằng **Pillow** kết hợp `ImageOps.exif_transpose()` để giữ nguyên định hướng đúng cho ảnh chụp từ điện thoại và sắp xếp nhãn `#1, #2...` từ trái sang phải giúp dễ kiểm tra hơn.

---

## 5. Tổng kết & Hỏi đáp (30 giây)
- Nhắc lại link GitHub repository chứa đầy đủ mã nguồn, `Dockerfile`, `README.md`, ảnh test và báo cáo `REPORT.md`.
- Cảm ơn giảng viên và sẵn sàng trả lời câu hỏi.
