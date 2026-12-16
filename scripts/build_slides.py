"""Generate the SE005 Final Project PowerPoint presentation (.pptx)."""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = PROJECT_ROOT / "SE005_People_Counting_Presentation.pptx"
RESULTS_DIR = PROJECT_ROOT / "test_results"

# Matching the course slide palette (Dark Navy + Teal accents + Clean Light Canvas)
NAVY = RGBColor(15, 23, 42)
NAVY_SOFT = RGBColor(30, 41, 59)
TEAL = RGBColor(13, 148, 136)
TEAL_LIGHT = RGBColor(204, 251, 241)
BG_LIGHT = RGBColor(248, 250, 252)
WHITE = RGBColor(255, 255, 255)
TEXT_DARK = RGBColor(15, 23, 42)
TEXT_MUTED = RGBColor(100, 116, 139)
BORDER = RGBColor(226, 232, 240)
FONT_NAME = "Segoe UI"


def set_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header_and_footer(slide, title: str, subtitle: str, page_num: int) -> None:
    set_bg(slide, BG_LIGHT)

    # Top teal accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.1))
    bar.fill.solid()
    bar.fill.fore_color.rgb = TEAL
    bar.line.fill.background()

    # Title
    tb = slide.shapes.add_textbox(Inches(0.65), Inches(0.32), Inches(12.0), Inches(0.6))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.name = FONT_NAME
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = NAVY

    # Subtitle
    stb = slide.shapes.add_textbox(Inches(0.65), Inches(0.92), Inches(12.0), Inches(0.4))
    stf = stb.text_frame
    stf.word_wrap = True
    sp = stf.paragraphs[0]
    sp.text = subtitle
    sp.font.name = FONT_NAME
    sp.font.size = Pt(14)
    sp.font.color.rgb = TEAL

    # Footer line
    fline = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(6.95), Inches(12.03), Inches(0.02))
    fline.fill.solid()
    fline.fill.fore_color.rgb = BORDER
    fline.line.fill.background()

    # Footer text
    ft = slide.shapes.add_textbox(Inches(0.65), Inches(7.02), Inches(9.0), Inches(0.35))
    fp = ft.text_frame.paragraphs[0]
    fp.text = "SE005 Final Project · #8 People Counting Web App"
    fp.font.name = FONT_NAME
    fp.font.size = Pt(10.5)
    fp.font.color.rgb = TEXT_MUTED

    pn = slide.shapes.add_textbox(Inches(11.6), Inches(7.02), Inches(1.08), Inches(0.35))
    pnp = pn.text_frame.paragraphs[0]
    pnp.alignment = PP_ALIGN.RIGHT
    pnp.text = str(page_num)
    pnp.font.name = FONT_NAME
    pnp.font.size = Pt(10.5)
    pnp.font.bold = True
    pnp.font.color.rgb = NAVY


def add_card(slide, left: float, top: float, width: float, height: float, fill_color: RGBColor = WHITE):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height),
    )
    shape.adjustments[0] = 0.05
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.color.rgb = BORDER
    shape.line.width = Pt(1)
    return shape


def add_bullets(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    heading: str,
    bullets: list[str],
    font_size: int = 14,
) -> None:
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True

    hp = tf.paragraphs[0]
    hp.text = heading
    hp.font.name = FONT_NAME
    hp.font.size = Pt(16)
    hp.font.bold = True
    hp.font.color.rgb = NAVY
    hp.space_after = Pt(8)

    for item in bullets:
        p = tf.add_paragraph()
        p.text = f"•  {item}"
        p.font.name = FONT_NAME
        p.font.size = Pt(font_size)
        p.font.color.rgb = TEXT_DARK
        p.space_after = Pt(7)


def build_presentation() -> Path:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: Title Slide (Dark Navy matching SE005 Slide 1)
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    set_bg(s1, NAVY)

    accent = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.45), Inches(1.4), Inches(0.1))
    accent.fill.solid()
    accent.fill.fore_color.rgb = TEAL
    accent.line.fill.background()

    badge = s1.shapes.add_textbox(Inches(0.8), Inches(1.75), Inches(11.0), Inches(0.45))
    bp = badge.text_frame.paragraphs[0]
    bp.text = "SE005 · ĐỒ ÁN CUỐI KỲ MÔN GIỚI THIỆU NGÀNH KỸ THUẬT PHẦN MỀM"
    bp.font.name = FONT_NAME
    bp.font.size = Pt(14)
    bp.font.bold = True
    bp.font.color.rgb = TEAL_LIGHT

    title = s1.shapes.add_textbox(Inches(0.8), Inches(2.3), Inches(11.5), Inches(1.4))
    tf = title.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "People Counting Web App"
    p.font.name = FONT_NAME
    p.font.size = Pt(46)
    p.font.bold = True
    p.font.color.rgb = WHITE

    sub = s1.shapes.add_textbox(Inches(0.8), Inches(3.45), Inches(11.0), Inches(0.9))
    stf = sub.text_frame
    stf.word_wrap = True
    sp = stf.paragraphs[0]
    sp.text = "Ứng dụng web AI đếm số người trong ảnh đám đông — FastAPI · Pretrained YOLO11m (1280px) · Docker"
    sp.font.name = FONT_NAME
    sp.font.size = Pt(20)
    sp.font.color.rgb = RGBColor(203, 213, 225)

    meta_box = add_card(s1, 0.8, 4.65, 11.7, 2.05, NAVY_SOFT)
    meta_box.line.color.rgb = TEAL
    mt = s1.shapes.add_textbox(Inches(1.1), Inches(4.85), Inches(11.1), Inches(1.7))
    mtf = mt.text_frame
    mtf.word_wrap = True
    lines = [
        "Đề tài số 8: People Counting (Crowd photo → Number of people detected)",
        "Thành viên: Nguyễn Anh Khoa (26520919)  ·  Trần Ngọc Quốc Khánh (26520890)",
        "                    Lê Gia Phúc (26521617)  ·  Phùng Hải Đăng (26520257)",
        "GitHub Repository: https://github.com/haidang14042008-sketch/SE005-people-couting",
    ]
    for i, text in enumerate(lines):
        mp = mtf.paragraphs[0] if i == 0 else mtf.add_paragraph()
        mp.text = text
        mp.font.name = FONT_NAME
        mp.font.size = Pt(13.5)
        mp.font.color.rgb = WHITE if i == 0 else RGBColor(203, 213, 225)
        mp.font.bold = i == 0
        mp.space_after = Pt(5)

    # =========================================================================
    # SLIDE 2: Problem, Intended User & Main Requirements
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    add_header_and_footer(
        s2,
        "1. Bài toán, Người dùng & Yêu cầu chính",
        "Định nghĩa vấn đề thực tế và phạm vi ứng dụng theo nguyên tắc One screen. One action. One result.",
        2,
    )

    add_card(s2, 0.65, 1.55, 5.8, 5.1)
    add_bullets(
        s2,
        0.95,
        1.8,
        5.2,
        4.6,
        "Bài toán & Người dùng mục tiêu",
        [
            "Đếm thủ công số người trong ảnh sự kiện, lớp học hay sảnh trường dễ sai sót và mất thời gian.",
            "Người dùng: ban tổ chức sự kiện sinh viên, quản lý thư viện/hội trường, bảo vệ khu vực công cộng.",
            "Giải pháp: ứng dụng web gọn nhẹ giúp tải 1 ảnh và nhận ngay số người kèm khung đối chiếu.",
            "Chạy hoàn toàn offline bằng Docker trên CPU, không phụ thuộc API key bên ngoài.",
        ],
        font_size=14,
    )

    add_card(s2, 6.85, 1.55, 5.83, 5.1)
    add_bullets(
        s2,
        7.15,
        1.8,
        5.25,
        4.6,
        "Yêu cầu chức năng & Input / Output",
        [
            "Input: 1 ảnh (JPG, PNG, WEBP, BMP ≤ 15 MB) + ngưỡng tin cậy confidence (mặc định 0.25).",
            "Action: 1 nút duy nhất 'Đếm người (Count People)'.",
            "Output: tổng số người (số nguyên), ảnh vẽ khung đánh số #1, #2... kèm độ tin cậy %, và bảng tọa độ.",
            "Xử lý lỗi: từ chối tệp không phải ảnh, ảnh hỏng, vượt dung lượng hoặc ngưỡng không hợp lệ.",
        ],
        font_size=14,
    )

    # =========================================================================
    # SLIDE 3: System Architecture & AI Flow (Input -> Model -> Output)
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    add_header_and_footer(
        s3,
        "2. Luồng hoạt động: Input → AI Model → Output",
        "Kiến trúc tách biệt Frontend – Backend – AI Detector, dễ hiểu và dễ bảo trì",
        3,
    )

    steps = [
        ("1. INPUT", "Người dùng tải 1 ảnh\n& chọn ngưỡng\nconfidence (0.25)"),
        ("2. WEB UI", "HTML / CSS / JS\ngửi POST /api/count\ndạng multipart"),
        ("3. FASTAPI", "Kiểm tra tệp ảnh,\nchuẩn hóa hướng\nEXIF bằng Pillow"),
        ("4. YOLO11m", "Pretrained COCO\n1280px + Auto Tiling\nlọc classes=[0]"),
        ("5. OUTPUT", "Tổng số người +\nảnh khung đánh số\n+ bảng chi tiết"),
    ]
    start_x = 0.65
    box_w = 2.18
    gap = 0.28
    for idx, (head, body) in enumerate(steps):
        x = start_x + idx * (box_w + gap)
        box = add_card(s3, x, 1.75, box_w, 2.25, NAVY if idx == 3 else WHITE)
        if idx == 3:
            box.line.color.rgb = TEAL
            box.line.width = Pt(2)

        tb = s3.shapes.add_textbox(Inches(x + 0.14), Inches(1.92), Inches(box_w - 0.28), Inches(1.9))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.alignment = PP_ALIGN.CENTER
        p1.text = head
        p1.font.name = FONT_NAME
        p1.font.size = Pt(14)
        p1.font.bold = True
        p1.font.color.rgb = TEAL_LIGHT if idx == 3 else TEAL
        p1.space_after = Pt(10)

        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        p2.text = body
        p2.font.name = FONT_NAME
        p2.font.size = Pt(12.5)
        p2.font.color.rgb = WHITE if idx == 3 else TEXT_DARK

        if idx < len(steps) - 1:
            arr = s3.shapes.add_textbox(Inches(x + box_w), Inches(2.55), Inches(gap), Inches(0.5))
            ap = arr.text_frame.paragraphs[0]
            ap.alignment = PP_ALIGN.CENTER
            ap.text = "→"
            ap.font.name = FONT_NAME
            ap.font.size = Pt(20)
            ap.font.bold = True
            ap.font.color.rgb = TEAL

    add_card(s3, 0.65, 4.35, 12.03, 2.3)
    add_bullets(
        s3,
        0.95,
        4.55,
        11.4,
        1.95,
        "Vì sao nâng cấp từ YOLOv8n lên Pretrained YOLO11m (1280px + Auto Tiling)?",
        [
            "Thử nghiệm ban đầu với YOLOv8n (640px) bỏ sót nhiều người ở xa/đám đông và nhạy với ngưỡng confidence.",
            "YOLO11m ở độ phân giải 1280px + IoU 0.60 + tự động quét chia ô 2×2 giúp giữ 1 ngưỡng cố định 0.30 vẫn rất ổn định.",
            "Chạy hoàn toàn offline trên CPU, không cần API key — đúng phạm vi hiểu Input/Model/Output của SE005.",
        ],
        font_size=13.5,
    )

    # =========================================================================
    # SLIDE 4: Implementation & Docker Packaging
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    add_header_and_footer(
        s4,
        "3. Công nghệ, Cấu trúc mã nguồn & Đóng gói Docker",
        "Sẵn sàng chạy trên mọi máy chỉ với một lệnh docker compose up --build",
        4,
    )

    add_card(s4, 0.65, 1.55, 5.85, 5.1)
    add_bullets(
        s4,
        0.95,
        1.8,
        5.25,
        4.6,
        "Cấu trúc dự án gọn gàng",
        [
            "app/main.py — FastAPI endpoints (/, /health, /api/count).",
            "app/detector.py — Class PeopleCounter bọc YOLOv8n và vẽ khung Pillow.",
            "app/static/ — Giao diện 1 màn hình (index.html, style.css, app.js).",
            "tests/test_api.py — 6 bài test tự động bằng pytest (đạt 6/6).",
            "test_images/ & scripts/run_test_cases.py — 3 ảnh mẫu và script đánh giá.",
        ],
        font_size=13.5,
    )

    add_card(s4, 6.8, 1.55, 5.88, 5.1, NAVY)
    tb4 = s4.shapes.add_textbox(Inches(7.1), Inches(1.8), Inches(5.3), Inches(4.6))
    tf4 = tb4.text_frame
    tf4.word_wrap = True
    h4 = tf4.paragraphs[0]
    h4.text = "Chạy ứng dụng bằng Docker"
    h4.font.name = FONT_NAME
    h4.font.size = Pt(17)
    h4.font.bold = True
    h4.font.color.rgb = TEAL_LIGHT
    h4.space_after = Pt(12)

    docker_lines = [
        "1. Base image: python:3.11-slim",
        "2. Cài PyTorch CPU wheel để tối ưu dung lượng",
        "3. Tải sẵn trọng số yolo11m.pt ngay lúc build image",
        "4. Chạy container với 1 câu lệnh:",
        "    docker compose up --build",
        "5. Mở trình duyệt tại:",
        "    http://localhost:8000",
    ]
    for line in docker_lines:
        p = tf4.add_paragraph()
        p.text = line
        p.font.name = "Consolas" if line.startswith("    ") else FONT_NAME
        p.font.size = Pt(13.5)
        p.font.color.rgb = TEAL_LIGHT if line.startswith("    ") else WHITE
        p.space_after = Pt(9)

    # =========================================================================
    # SLIDE 5: 3 Real Test Cases — Visual Evidence
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    add_header_and_footer(
        s5,
        "4. Kết quả kiểm thử thực tế (YOLO11m · 1280px · Confidence cố định = 0.30)",
        "Đối chiếu trực tiếp kết quả thực tế ở cùng một ngưỡng 0.30 (không cần chỉnh tay)",
        5,
    )

    cases = [
        (
            "Case 1 · Nhóm nhỏ rõ nét",
            RESULTS_DIR / "case1_small_group_annotated.jpg",
            "Kỳ vọng: 4  |  Thực tế: 4 người",
            "Độ tin cậy: 89.4% – 93.1% · Ổn định tuyệt đối",
        ),
        (
            "Case 2 · Quảng trường đông người",
            RESULTS_DIR / "case2_crowd_plaza_annotated.jpg",
            "Kỳ vọng: 13  |  Thực tế: 13 người",
            "Min conf tăng từ 40.6% (v8n) → 86.4% (YOLO11m)",
        ),
        (
            "Case 4 · Đám đông lễ hội dày",
            RESULTS_DIR / "case4_dense_crowd_annotated.jpg",
            "v8n cũ: 14–15  →  Mới: 25 người",
            "Auto Tiling 2×2 + YuNet Face Fusion · Case 3 trống: 0/0",
        ),
    ]

    col_w = 3.82
    col_gap = 0.28
    for i, (ctitle, img_path, metric, note) in enumerate(cases):
        x = 0.65 + i * (col_w + col_gap)
        add_card(s5, x, 1.55, col_w, 5.1)

        ctb = s5.shapes.add_textbox(Inches(x + 0.16), Inches(1.7), Inches(col_w - 0.32), Inches(0.45))
        cp = ctb.text_frame.paragraphs[0]
        cp.text = ctitle
        cp.font.name = FONT_NAME
        cp.font.size = Pt(14)
        cp.font.bold = True
        cp.font.color.rgb = NAVY

        if img_path.exists():
            s5.shapes.add_picture(str(img_path), Inches(x + 0.16), Inches(2.2), width=Inches(col_w - 0.32))

        mtb = s5.shapes.add_textbox(Inches(x + 0.16), Inches(4.55), Inches(col_w - 0.32), Inches(1.8))
        mtf = mtb.text_frame
        mtf.word_wrap = True
        mp1 = mtf.paragraphs[0]
        mp1.text = metric
        mp1.font.name = FONT_NAME
        mp1.font.size = Pt(14)
        mp1.font.bold = True
        mp1.font.color.rgb = TEAL
        mp1.space_after = Pt(8)

        mp2 = mtf.add_paragraph()
        mp2.text = note
        mp2.font.name = FONT_NAME
        mp2.font.size = Pt(12.5)
        mp2.font.color.rgb = TEXT_MUTED

    # =========================================================================
    # SLIDE 6: Independent Learning & AI Suggestion Tested/Changed
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    add_header_and_footer(
        s6,
        "5. Kiến thức tự học & Gợi ý của AI đã kiểm chứng/chỉnh sửa",
        "Trả lời trực tiếp tiêu chí đánh giá của môn SE005 (Slide 8)",
        6,
    )

    add_card(s6, 0.65, 1.6, 5.8, 5.0)
    add_bullets(
        s6,
        0.95,
        1.85,
        5.2,
        4.5,
        "Kiến thức nhóm tự tìm hiểu",
        [
            "Đóng gói ứng dụng AI chạy offline với Docker & Docker Compose.",
            "Tận dụng Docker layer cache (copy requirements.txt trước mã nguồn app/) để build lại nhanh hơn.",
            "Tải sẵn tệp trọng số yolov8n.pt ngay trong bước docker build để container khởi động nhanh và không phụ thuộc Internet lúc demo.",
            "Viết kiểm thử tự động FastAPI với TestClient và pytest (6/6 test cases pass).",
        ],
        font_size=13.5,
    )

    add_card(s6, 6.85, 1.6, 5.83, 5.0)
    add_bullets(
        s6,
        7.15,
        1.85,
        5.25,
        4.5,
        "Gợi ý của AI đã kiểm chứng & chỉnh sửa",
        [
            "Gợi ý ban đầu: dùng YOLOv8n (640px) mặc định và pip install ultralytics trực tiếp trong Docker.",
            "Kiểm chứng thực tế: YOLOv8n bỏ sót nhiều người trên đám đông dày (chỉ đếm 14–15 người ở Case 4) và phải liên tục chỉnh confidence.",
            "Chỉnh sửa 1: nâng cấp YOLO11m Đa tỉ lệ (640px cận cảnh / 1280px + chia ô 2×2 đám đông) + YuNet Face Fusion → ổn định ở ngưỡng 0.30.",
            "Chỉnh sửa 2: cài PyTorch CPU wheel trong Dockerfile (giảm ~2 GB) và chuẩn hóa xoay EXIF bằng Pillow.",
        ],
        font_size=13.5,
    )

    # =========================================================================
    # SLIDE 7: Team Contributions & Live Demo
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    add_header_and_footer(
        s7,
        "6. Phân công nhóm & Demo trực tiếp",
        "Tổng kết đóng góp thành viên và sẵn sàng demo trực tiếp tại http://localhost:8000",
        7,
    )

    table_shape = s7.shapes.add_table(5, 4, Inches(0.65), Inches(1.55), Inches(12.03), Inches(3.25))
    table = table_shape.table
    table.columns[0].width = Inches(2.65)
    table.columns[1].width = Inches(1.5)
    table.columns[2].width = Inches(6.48)
    table.columns[3].width = Inches(1.4)

    headers = ["Họ và tên", "MSSV", "Công việc đảm nhận", "Đóng góp"]
    rows = [
        ["Nguyễn Anh Khoa", "26520919", "Phân tích bài toán, thiết kế luồng hệ thống & tích hợp mô hình YOLOv8n (detector.py)", "25%"],
        ["Trần Ngọc Quốc Khánh", "26520890", "Xây dựng Backend FastAPI (main.py), kiểm tra dữ liệu đầu vào & chuẩn hóa ảnh EXIF", "25%"],
        ["Lê Gia Phúc", "26521617", "Thiết kế & lập trình giao diện Web 1 màn hình (HTML/CSS/JS) và đối chiếu khung", "25%"],
        ["Phùng Hải Đăng", "26520257", "Cấu hình Docker, chuẩn bị 3 ảnh test, kiểm thử pytest, báo cáo & slide thuyết trình", "25%"],
    ]

    for c_idx, htext in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = htext
        p.font.name = FONT_NAME
        p.font.size = Pt(12.5)
        p.font.bold = True
        p.font.color.rgb = WHITE

    for r_idx, rdata in enumerate(rows, start=1):
        for c_idx, val in enumerate(rdata):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if r_idx % 2 == 1 else BG_LIGHT
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = FONT_NAME
            p.font.size = Pt(12)
            p.font.color.rgb = TEXT_DARK

    demo_card = add_card(s7, 0.65, 5.05, 12.03, 1.55, NAVY)
    demo_card.line.color.rgb = TEAL
    dtb = s7.shapes.add_textbox(Inches(0.95), Inches(5.25), Inches(11.4), Inches(1.15))
    dtf = dtb.text_frame
    dtf.word_wrap = True
    dp1 = dtf.paragraphs[0]
    dp1.text = "LIVE DEMO — http://localhost:8000"
    dp1.font.name = FONT_NAME
    dp1.font.size = Pt(20)
    dp1.font.bold = True
    dp1.font.color.rgb = TEAL_LIGHT
    dp1.space_after = Pt(6)

    dp2 = dtf.add_paragraph()
    dp2.text = "Cảm ơn thầy/cô và các bạn đã lắng nghe! Nhóm xin phép demo trực tiếp trên 3 ảnh test mẫu."
    dp2.font.name = FONT_NAME
    dp2.font.size = Pt(14)
    dp2.font.color.rgb = WHITE

    try:
        prs.save(str(OUT_PATH))
        return OUT_PATH
    except PermissionError:
        fallback = PROJECT_ROOT / "SE005_People_Counting_Presentation_v2.pptx"
        prs.save(str(fallback))
        return fallback


if __name__ == "__main__":
    saved = build_presentation()
    print(f"Generated presentation: {saved}")
