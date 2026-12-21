"""Generate the detailed 10-slide SE005 Final Project PowerPoint presentation (.pptx)
with native Morph transitions, real annotated test images, and full project specs."""

from __future__ import annotations

from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = PROJECT_ROOT / "SE005_People_Counting_Presentation.pptx"
RESULTS_DIR = PROJECT_ROOT / "test_results"

# Refined Editorial Palette matching the redesigned web app & SE005 visual clarity
BG_LIGHT = RGBColor(246, 243, 238)       # Warm editorial off-white
BG_DARK = RGBColor(18, 16, 14)           # Deep espresso-charcoal
CARD_LIGHT = RGBColor(255, 255, 255)
CARD_DARK = RGBColor(29, 25, 22)
CARD_SOFT = RGBColor(238, 233, 225)
INK = RGBColor(22, 19, 17)
MUTED = RGBColor(102, 95, 88)
IVORY = RGBColor(244, 240, 234)
STONE = RGBColor(168, 160, 151)
BRONZE = RGBColor(176, 126, 78)          # Warm bronze accent
BRONZE_LIGHT = RGBColor(224, 194, 160)
TEAL_ACCENT = RGBColor(15, 118, 110)     # Clean technical accent for pass/metrics
CRIMSON_SOFT = RGBColor(168, 56, 56)     # Subtle alert/limitation accent
BORDER_LIGHT = RGBColor(221, 214, 204)
BORDER_DARK = RGBColor(54, 46, 40)

FONT = "Segoe UI"
MONO = "Consolas"

MC_NS = "http://schemas.openxmlformats.org/markup-compatibility/2006"
P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
P14_NS = "http://schemas.microsoft.com/office/powerpoint/2010/main"
P159_NS = "http://schemas.microsoft.com/office/powerpoint/2015/09/main"


def set_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_morph(slide, duration_ms: int = 650) -> None:
    mc_alt = etree.Element(f"{{{MC_NS}}}AlternateContent", nsmap={"mc": MC_NS})
    choice = etree.SubElement(mc_alt, f"{{{MC_NS}}}Choice", nsmap={"p159": P159_NS}, Requires="p159")
    trans = etree.SubElement(choice, f"{{{P_NS}}}transition", nsmap={"p": P_NS, "p14": P14_NS}, spd="med", advClick="1")
    trans.set(f"{{{P14_NS}}}dur", str(duration_ms))
    etree.SubElement(trans, f"{{{P159_NS}}}morph", option="byObject")

    fallback = etree.SubElement(mc_alt, f"{{{MC_NS}}}Fallback")
    tfade = etree.SubElement(fallback, f"{{{P_NS}}}transition", nsmap={"p": P_NS}, spd="med", advClick="1")
    etree.SubElement(tfade, f"{{{P_NS}}}fade")

    sld = slide._element
    cSld = sld.find(f"{{{P_NS}}}cSld")
    sld.insert(list(sld).index(cSld) + 1, mc_alt)


def add_rect(
    slide,
    name: str,
    left: float,
    top: float,
    width: float,
    height: float,
    fill: RGBColor,
    border: RGBColor | None = None,
    border_pt: float = 1.0,
    rounded: bool = True,
    radius: float = 0.05,
):
    st = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(st, Inches(left), Inches(top), Inches(width), Inches(height))
    sh.name = name
    if rounded and len(sh.adjustments) > 0:
        sh.adjustments[0] = radius
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if border is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = border
        sh.line.width = Pt(border_pt)
    return sh


def add_text(
    slide,
    name: str,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    size: int = 13,
    bold: bool = False,
    color: RGBColor = INK,
    font_name: str = FONT,
    align=PP_ALIGN.LEFT,
    line_spacing: float = 1.22,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.text = line
        p.font.name = font_name
        p.font.size = Pt(size)
        p.font.bold = bold
        p.font.color.rgb = color
        p.line_spacing = line_spacing
        p.space_after = Pt(4)
    return tb


def add_bullets(
    slide,
    name: str,
    left: float,
    top: float,
    width: float,
    height: float,
    heading: str,
    items: list[str],
    dark: bool = False,
    head_color: RGBColor | None = None,
    font_size: int = 12.5,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)

    hp = tf.paragraphs[0]
    hp.text = heading
    hp.font.name = FONT
    hp.font.size = Pt(14.5)
    hp.font.bold = True
    hp.font.color.rgb = head_color if head_color else (BRONZE_LIGHT if dark else INK)
    hp.space_after = Pt(8)

    body_col = IVORY if dark else INK
    for item in items:
        p = tf.add_paragraph()
        p.text = f"•  {item}"
        p.font.name = FONT
        p.font.size = Pt(font_size)
        p.font.color.rgb = body_col
        p.line_spacing = 1.24
        p.space_after = Pt(6)
    return tb


def add_chrome(slide, page: int, total: int, kicker: str, title: str, subtitle: str, dark: bool = False) -> None:
    set_bg(slide, BG_DARK if dark else BG_LIGHT)

    # Persistent Morph progress bar across top!
    prog_w = 13.333 * (page / total)
    add_rect(slide, "!!progress_track", 0, 0, 13.333, 0.08, BORDER_DARK if dark else BORDER_LIGHT, rounded=False)
    add_rect(slide, "!!progress_fill", 0, 0, prog_w, 0.08, BRONZE, rounded=False)

    add_text(slide, "!!kicker", 0.65, 0.25, 9.0, 0.28, kicker, size=10, bold=True, color=BRONZE_LIGHT if dark else BRONZE)
    add_text(slide, "!!title", 0.65, 0.52, 12.0, 0.55, title, size=24, bold=True, color=IVORY if dark else INK)
    add_text(slide, "!!subtitle", 0.65, 1.04, 12.0, 0.35, subtitle, size=12.5, bold=False, color=STONE if dark else MUTED)

    # Footer
    add_rect(slide, f"fline_{page}", 0.65, 6.96, 12.03, 0.015, BORDER_DARK if dark else BORDER_LIGHT, rounded=False)
    add_text(
        slide,
        f"fleft_{page}",
        0.65,
        7.03,
        9.5,
        0.3,
        "SE005 Final Project · #8 People Counting Web App (FastAPI · YOLO11m · YuNet · Docker)",
        size=9.5,
        color=STONE if dark else MUTED,
    )
    add_text(
        slide,
        f"fright_{page}",
        11.4,
        7.03,
        1.28,
        0.3,
        f"{page:02d} / {total:02d}",
        size=10,
        bold=True,
        color=BRONZE_LIGHT if dark else INK,
        align=PP_ALIGN.RIGHT,
    )


def build_presentation() -> Path:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    total = 10

    # =========================================================================
    # SLIDE 1 — Title Slide (Dark Espresso Editorial)
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, BG_DARK)
    add_rect(s1, "!!progress_track", 0, 0, 13.333, 0.08, BORDER_DARK, rounded=False)
    add_rect(s1, "!!progress_fill", 0, 0, 13.333 * (1 / total), 0.08, BRONZE, rounded=False)

    add_rect(s1, "!!accent_bar", 0.8, 1.15, 1.3, 0.06, BRONZE, rounded=False)
    add_text(
        s1,
        "!!kicker",
        0.8,
        1.35,
        11.5,
        0.38,
        "SE005 · ĐỒ ÁN CUỐI KỲ MÔN GIỚI THIỆU NGÀNH KỸ THUẬT PHẦN MỀM",
        size=12,
        bold=True,
        color=BRONZE_LIGHT,
    )
    add_text(s1, "!!title", 0.8, 1.85, 11.7, 1.1, "People Counting Web App", size=46, bold=True, color=IVORY)
    add_text(
        s1,
        "!!subtitle",
        0.8,
        2.95,
        11.5,
        0.7,
        "Ứng dụng Web AI đếm số người trong ảnh đám đông & Camera trực tiếp\nFastAPI  ·  Pretrained YOLO11m (Đa tỉ lệ + Chia ô 2×2)  ·  OpenCV YuNet  ·  Docker",
        size=16,
        color=STONE,
        line_spacing=1.35,
    )

    # Tech pills
    techs = ["Đề tài #8 · People Counting", "Offline CPU · No API Key", "11/11 Pytest Passed", "Docker Ready"]
    for i, t in enumerate(techs):
        p = add_rect(s1, f"tp_{i}", 0.8 + i * 2.95, 4.0, 2.75, 0.42, CARD_DARK, BRONZE if i == 0 else BORDER_DARK, 1.1, True, 0.5)
        tf = p.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        pr = tf.paragraphs[0]
        pr.alignment = PP_ALIGN.CENTER
        pr.text = t
        pr.font.name = FONT
        pr.font.size = Pt(11)
        pr.font.bold = True
        pr.font.color.rgb = BRONZE_LIGHT if i == 0 else IVORY

    # Team & GitHub Card
    add_rect(s1, "meta_card", 0.8, 4.8, 11.73, 2.0, CARD_DARK, BORDER_DARK, 1.2, True, 0.06)
    add_text(
        s1,
        "meta_text",
        1.1,
        5.0,
        11.2,
        1.65,
        "THÀNH VIÊN NHÓM (4 THÀNH VIÊN — ĐÓNG GÓP 25% MỖI NGƯỜI)\n"
        "•  Nguyễn Anh Khoa (26520919)   ·   Trần Ngọc Quốc Khánh (26520890)\n"
        "•  Lê Gia Phúc (26521617)           ·   Phùng Hải Đăng (26520257)\n"
        "GitHub Repository:  https://github.com/haidang14042008-sketch/SE005-people-couting",
        size=13,
        color=IVORY,
        line_spacing=1.42,
    )

    # =========================================================================
    # SLIDE 2 — Bài toán, Người dùng & Đặc tả Yêu cầu (Input / Output)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_morph(s2)
    add_chrome(
        s2,
        2,
        total,
        "01 · ĐỊNH NGHĨA BÀI TOÁN & YÊU CẦU",
        "Bài toán thực tế, Người dùng mục tiêu & Đặc tả Input / Output",
        "Bám sát nguyên tắc One screen. One action. One result. với đầy đủ kiểm tra lỗi đầu vào",
    )

    add_rect(s2, "s2_c1", 0.65, 1.55, 5.8, 2.45, CARD_LIGHT, BORDER_LIGHT)
    add_bullets(
        s2,
        "s2_b1",
        0.9,
        1.72,
        5.3,
        2.15,
        "Bài toán & Người dùng mục tiêu",
        [
            "Đếm thủ công số người trong ảnh sự kiện, lớp học, hội trường tốn thời gian và dễ sai sót khi đông hoặc che khuất.",
            "Người dùng: ban tổ chức sự kiện/CLB sinh viên, quản lý thư viện, phòng tự học, khu vực công cộng.",
            "Mục tiêu: chạy hoàn toàn offline bằng Docker trên CPU, không phụ thuộc API key trả phí.",
        ],
        font_size=12,
    )

    add_rect(s2, "s2_c2", 0.65, 4.2, 5.8, 2.55, CARD_LIGHT, BORDER_LIGHT)
    add_bullets(
        s2,
        "s2_b2",
        0.9,
        4.37,
        5.3,
        2.25,
        "Yêu cầu chức năng chính (FR1–FR5)",
        [
            "FR1: Tải lên 1 ảnh (JPG/PNG/WEBP/BMP ≤ 15 MB) bằng kéo-thả hoặc chọn tệp.",
            "FR2: Đếm trực tiếp theo thời gian thực qua Webcam PC hoặc Camera điện thoại.",
            "FR3: Chọn chế độ Tự động / Nhanh / Đám đông và tinh chỉnh ngưỡng tin cậy (0.10–0.85).",
            "FR4–FR5: Trả số người + khung màu đối chiếu (Có khung / Ảnh gốc) & từ chối tệp lỗi (400/413).",
        ],
        font_size=11.5,
    )

    add_rect(s2, "s2_c3", 6.75, 1.55, 5.93, 5.2, CARD_DARK, BORDER_DARK)
    add_text(s2, "s2_io_h", 7.05, 1.75, 5.3, 0.38, "Đặc tả giao tiếp API — POST /api/count", size=14.5, bold=True, color=BRONZE_LIGHT)
    add_text(
        s2,
        "s2_io_code",
        7.05,
        2.2,
        5.35,
        4.35,
        "INPUT (multipart/form-data):\n"
        "  file          : Tệp ảnh (≤ 15 MB) hoặc khung hình camera\n"
        "  confidence    : 0.05 .. 0.95  (mặc định 0.30)\n"
        "  mode          : auto | standard | crowd | live\n"
        "  include_image : true (ảnh) | false (tăng tốc camera)\n\n"
        "OUTPUT (application/json):\n"
        "  {\n"
        "    \"count\": 13,\n"
        "    \"model\": \"yolo11m.pt\",\n"
        "    \"strategy\": \"Đa tỉ lệ (640px + 1280px)\",\n"
        "    \"inference_ms\": 1502.0,\n"
        "    \"detections\": [{\"id\": 1, \"label\": \"person\",\n"
        "                    \"confidence\": 0.92, \"bbox\": [...]}],\n"
        "    \"annotated_image\": \"data:image/jpeg;base64,...\"\n"
        "  }",
        size=10.8,
        color=IVORY,
        font_name=MONO,
        line_spacing=1.22,
    )

    # =========================================================================
    # SLIDE 3 — Kiến trúc 3 tầng & Luồng dữ liệu hệ thống
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_morph(s3)
    add_chrome(
        s3,
        3,
        total,
        "02 · KIẾN TRÚC HỆ THỐNG",
        "Kiến trúc 3 tầng: Frontend — FastAPI Backend — AI Engine",
        "Tách biệt rõ trách nhiệm (Separation of Concerns) giúp dễ nâng cấp mô hình và kiểm thử độc lập",
    )

    tiers = [
        (
            0.65,
            "TẦNG 1 · FRONTEND",
            "app/static/\n(HTML / CSS / JS)",
            [
                "Giao diện 1 màn hình 2 tab: Tải ảnh & Camera.",
                "Xem trước ảnh bằng URL.createObjectURL.",
                "Gửi FormData qua fetch POST /api/count.",
                "Hiển thị ảnh Base64 hoặc vẽ khung trực tiếp lên <canvas> 30 FPS.",
            ],
            False,
        ),
        (
            4.85,
            "TẦNG 2 · BACKEND",
            "app/main.py\n(FastAPI + Uvicorn)",
            [
                "lifespan() nạp sẵn model vào RAM 1 lần khi khởi động (warmup).",
                "3 Endpoints: GET /, GET /health, POST /api/count.",
                "Validate định dạng ảnh, giới hạn 15 MB, ngưỡng confidence & mode.",
                "Giải mã ảnh trong RAM (BytesIO), không ghi rác ra ổ cứng.",
            ],
            False,
        ),
        (
            9.05,
            "TẦNG 3 · AI ENGINE",
            "app/detector.py\n(PeopleCounter)",
            [
                "Chuẩn hóa xoay EXIF cho ảnh điện thoại.",
                "Pretrained YOLO11m lọc lớp classes=[0] (person).",
                "Đa tỉ lệ 640/1280px + tự động chia ô 2×2.",
                "OpenCV YuNet Face-Body 1-1 Fusion + vẽ khung Pillow.",
            ],
            True,
        ),
    ]

    for idx, (x, tag, mod, pts, is_dark) in enumerate(tiers):
        add_rect(s3, f"t3_{idx}", x, 1.6, 3.63, 4.15, CARD_DARK if is_dark else CARD_LIGHT, BRONZE if is_dark else BORDER_LIGHT, 1.5 if is_dark else 1.0)
        add_text(s3, f"t3_tag_{idx}", x + 0.22, 1.78, 3.2, 0.28, tag, size=10, bold=True, color=BRONZE_LIGHT if is_dark else BRONZE)
        add_text(s3, f"t3_mod_{idx}", x + 0.22, 2.08, 3.2, 0.58, mod, size=14, bold=True, color=IVORY if is_dark else INK)
        add_bullets(s3, f"t3_b_{idx}", x + 0.2, 2.75, 3.25, 2.85, "", pts, dark=is_dark, font_size=11.5)
        if idx < 2:
            add_text(s3, f"arr3_{idx}", x + 3.63, 3.35, 0.57, 0.5, "→", size=24, bold=True, color=BRONZE, align=PP_ALIGN.CENTER)

    add_rect(s3, "s3_note", 0.65, 5.95, 12.03, 0.8, CARD_SOFT, BORDER_LIGHT)
    add_text(
        s3,
        "s3_note_t",
        0.9,
        6.12,
        11.5,
        0.5,
        "Lợi ích thiết kế: Backend hoàn toàn stateless (không lưu ảnh người dùng → bảo vệ quyền riêng tư), còn việc nâng cấp từ YOLOv8n lên YOLO11m + YuNet chỉ cần sửa gọn bên trong app/detector.py.",
        size=12,
        bold=False,
        color=INK,
    )

    # =========================================================================
    # SLIDE 4 — Thiết kế Thuật toán AI 4 Bước (Chi tiết kỹ thuật)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_morph(s4)
    add_chrome(
        s4,
        4,
        total,
        "03 · THUẬT TOÁN AI CỐT LÕI",
        "Pipeline nhận diện 4 bước: Đa tỉ lệ YOLO11m + YuNet Face Fusion",
        "Kết hợp nhận diện cơ thể (body) và khuôn mặt (face) để xử lý tốt cả ảnh selfie cận cảnh lẫn đám đông 100+ người",
    )

    steps_s4 = [
        (
            "BƯỚC 1",
            "Chuẩn hóa EXIF &\nQuét gốc 640px",
            "• ImageOps.exif_transpose() sửa ảnh điện thoại xoay ngang.\n"
            "• Chạy YOLO11m ở 640px (classes=[0], iou=0.60).\n"
            "• Nếu ảnh cận cảnh/selfie (< 6 người, cao ≥ 35% ảnh) → dừng ngay (~0.8s), tránh lệch vùng cảm thụ.",
        ),
        (
            "BƯỚC 2",
            "Đa tỉ lệ 1280px &\nChia ô 2×2 chồng lấp",
            "• Ảnh có người nhỏ (< 35% H) hoặc ≥ 6 người → quét thêm lượt 1280px.\n"
            "• Đám đông dày (≥ 15 người) → cắt lưới 2×2 chồng lấp 25%, quét từng ô ở 960px để phóng to người ở xa.",
        ),
        (
            "BƯỚC 3",
            "Khử trùng NMS &\nChống đếm đúp bàn",
            "• Gộp khung đa tỉ lệ bằng NMS (IoU ≥ 0.55) và loại mảnh vỡ sát mép chia ô (touches_seam).\n"
            "• Hàm _is_same_head_nested_duplicate gộp khung nửa thân/toàn thân cùng đỉnh đầu, vẫn giữ nguyên trẻ em đứng trước người lớn.",
        ),
        (
            "BƯỚC 4",
            "YuNet Face Fusion\n(Ghép 1-1 vùng đầu)",
            "• OpenCV YuNet (227 KB ONNX) quét thêm chia ô phóng to 1.5–2× (ngưỡng 0.50) bắt mặt đeo khẩu trang & hàng sau.\n"
            "• Ghép 1-1 theo khoảng cách gần đỉnh đầu nhất (top 42%), chỉ cộng thêm mặt chưa có khung thân (vẽ màu nâu đồng).",
        ),
    ]

    w4 = 2.84
    g4 = 0.22
    for i, (num, head, desc) in enumerate(steps_s4):
        x = 0.65 + i * (w4 + g4)
        is_hi = i == 3
        add_rect(s4, f"s4_b_{i}", x, 1.62, w4, 5.1, CARD_DARK if is_hi else CARD_LIGHT, BRONZE if is_hi else BORDER_LIGHT, 1.5 if is_hi else 1.0)
        add_text(s4, f"s4_n_{i}", x + 0.2, 1.82, w4 - 0.4, 0.3, num, size=10.5, bold=True, color=BRONZE_LIGHT if is_hi else BRONZE)
        add_text(s4, f"s4_h_{i}", x + 0.2, 2.15, w4 - 0.4, 0.68, head, size=14.5, bold=True, color=IVORY if is_hi else INK, line_spacing=1.15)
        add_rect(s4, f"s4_l_{i}", x + 0.2, 2.92, 0.7, 0.04, BRONZE, rounded=False)
        add_text(s4, f"s4_d_{i}", x + 0.2, 3.12, w4 - 0.4, 3.4, desc, size=11.5, color=IVORY if is_hi else INK, line_spacing=1.32)

    # =========================================================================
    # SLIDE 5 — Giao diện Tối giản & Tính năng Camera Trực tiếp
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_morph(s5)
    add_chrome(
        s5,
        5,
        total,
        "04 · GIAO DIỆN & CAMERA TRỰC TIẾP",
        "Giao diện Minimalism & Đếm người thời gian thực trên Camera",
        "Hỗ trợ linh hoạt cả tải ảnh tĩnh lẫn webcam máy tính và camera điện thoại (trước/sau)",
        dark=True,
    )

    add_rect(s5, "s5_c1", 0.65, 1.6, 5.85, 5.1, CARD_DARK, BORDER_DARK)
    add_bullets(
        s5,
        "s5_b1",
        0.95,
        1.82,
        5.25,
        4.65,
        "Thiết kế giao diện tối giản (Editorial UI)",
        [
            "Tông Đen – Nâu espresso – Xám đá – Trắng ngà với font Inter gọn nét, tập trung hoàn toàn vào bức ảnh và số người đếm được.",
            "Thanh chuyển tab dạng pill nổi ở giữa: [ Tải ảnh ]  |  [ Camera ].",
            "Chọn nhanh 3 chế độ dạng pill: Tự động · Nhanh · Đám đông + thanh trượt Confidence mặc định 0.30.",
            "Nút chuyển nhanh [ Có khung / Ảnh gốc ] ngay trên ảnh để giảng viên đối chiếu trực tiếp.",
            "Khung màu vàng cát (YOLO body) và màu nâu đồng (YuNet face) kèm bảng tọa độ chi tiết có thể đóng/mở.",
        ],
        dark=True,
        font_size=12.2,
    )

    add_rect(s5, "s5_c2", 6.8, 1.6, 5.88, 5.1, CARD_DARK, BRONZE, 1.4)
    add_bullets(
        s5,
        "s5_b2",
        7.1,
        1.82,
        5.3,
        4.65,
        "Cơ chế Camera trực tiếp tối ưu cho CPU (mode = live)",
        [
            "Mở luồng video trực tiếp bằng HTML5 navigator.mediaDevices.getUserMedia() (hỗ trợ đổi camera Trước / Sau trên điện thoại).",
            "Vòng lặp tuần tự có khóa liveInFlight: chỉ gửi khung tiếp theo sau khi khung trước trả về + nghỉ 120 ms → không bao giờ treo CPU.",
            "Tối ưu độ trễ: gửi mode='live' & include_image='false' (chạy 1 lượt 640px + YuNet, trả JSON tọa độ nhẹ không nén Base64).",
            "Trình duyệt vẽ khung trực tiếp lên lớp <canvas> theo tỷ lệ object-fit: contain đè lên video 30 FPS mượt mà.",
            "Tích hợp nút 'Chụp phân tích' (đóng băng khung chạy full Auto) và nút dự phòng capture='environment' khi điện thoại mở qua HTTP Wi-Fi.",
        ],
        dark=True,
        font_size=12,
    )

    # =========================================================================
    # SLIDE 6 — Cấu trúc mã nguồn, Pytest (11/11) & Đóng gói Docker
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_morph(s6)
    add_chrome(
        s6,
        6,
        total,
        "05 · KỸ THUẬT PHẦN MỀM, KIỂM THỬ & DOCKER",
        "Cấu trúc dự án, 11 bài kiểm thử tự động & Đóng gói Docker Offline",
        "Đảm bảo tính tái lập trên mọi máy (Windows / macOS / Linux) chỉ với 3 câu lệnh",
    )

    add_rect(s6, "s6_c1", 0.65, 1.55, 5.85, 2.5, CARD_LIGHT, BORDER_LIGHT)
    add_text(s6, "s6_t1", 0.9, 1.72, 5.3, 0.32, "Cấu trúc thư mục dự án gọn gàng", size=14, bold=True, color=INK)
    add_text(
        s6,
        "s6_tree",
        0.9,
        2.08,
        5.35,
        1.85,
        "app/          main.py · detector.py · static/(html,css,js)\n"
        "models/       face_detection_yunet_2023mar.onnx (227 KB)\n"
        "tests/        test_api.py (11 bài test pytest)\n"
        "scripts/      run_test_cases.py · build_slides.py\n"
        "test_images/  4 ảnh kiểm thử + test_results/ ảnh vẽ khung\n"
        "Docker        Dockerfile · docker-compose.yml · .dockerignore",
        size=10.5,
        color=INK,
        font_name=MONO,
        line_spacing=1.28,
    )

    add_rect(s6, "s6_c2", 0.65, 4.25, 5.85, 2.5, CARD_LIGHT, TEAL_ACCENT, 1.3)
    add_bullets(
        s6,
        "s6_b2",
        0.9,
        4.42,
        5.35,
        2.2,
        "Bộ kiểm thử tự động pytest (11 / 11 PASSED)",
        [
            "Kiểm tra Endpoints: GET /, GET /health, POST /api/count (auto & live).",
            "Kiểm tra Validation: từ chối tệp text (400), confidence=1.5 (400), mode sai (400), ảnh trắng trả về 0.",
            "3 Regression Tests cho lỗi thực tế: (1) người ngồi sau bàn không bị đếm đúp, (2) trẻ em trước người lớn giữ đủ 2, (3) sân khấu nhiều hàng không giật khung.",
        ],
        head_color=TEAL_ACCENT,
        font_size=11.5,
    )

    add_rect(s6, "s6_c3", 6.8, 1.55, 5.88, 5.2, CARD_DARK, BORDER_DARK)
    add_text(s6, "s6_dh", 7.1, 1.75, 5.3, 0.35, "Đóng gói Docker chạy Offline (Dockerfile)", size=14.5, bold=True, color=BRONZE_LIGHT)
    add_bullets(
        s6,
        "s6_db",
        7.1,
        2.18,
        5.3,
        2.2,
        "",
        [
            "Ảnh nền python:3.11-slim + libgl1, libglib2.0-0 cho OpenCV.",
            "Cài PyTorch CPU wheel trước → giảm ~2.5 GB CUDA không cần thiết.",
            "Tận dụng Docker Layer Cache (COPY requirements.txt trước app/) → rebuild sửa code chỉ mất ~2 giây.",
            "Tải sẵn yolo11m.pt & YuNet ngay khi build → demo không cần Internet.",
        ],
        dark=True,
        font_size=11.5,
    )
    add_rect(s6, "s6_cmd_box", 7.1, 4.55, 5.28, 1.9, RGBColor(14, 12, 11), BRONZE, 1.0)
    add_text(
        s6,
        "s6_cmd",
        7.3,
        4.7,
        4.9,
        1.65,
        "# 3 lệnh chạy thử từ GitHub:\n"
        "git clone https://github.com/haidang14042008-sketch/SE005-people-couting.git\n"
        "cd SE005-people-couting\n"
        "docker compose up --build\n"
        "# Mở trình duyệt: http://localhost:8000",
        size=10.2,
        color=BRONZE_LIGHT,
        font_name=MONO,
        line_spacing=1.28,
    )

    # =========================================================================
    # SLIDE 7 — Kết quả Kiểm thử Thực tế trên 4 Bộ Ảnh Chuẩn
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_morph(s7)
    add_chrome(
        s7,
        7,
        total,
        "06 · KẾT QUẢ KIỂM THỬ THỰC TẾ",
        "Kết quả chạy thật trên 4 tình huống (Ngưỡng cố định = 0.30)",
        "Báo cáo trung thực đầu vào, kỳ vọng và kết quả thực tế (không chỉnh ngưỡng tay cho từng ảnh)",
    )

    cases = [
        (
            "Case 1 · Nhóm nhỏ rõ nét",
            RESULTS_DIR / "case1_small_group_annotated.jpg",
            "Kỳ vọng: 4  |  Thực tế: 4",
            "Cận cảnh 640px · ~0.8s\nĐộ tin cậy: 85.3% – 93.1%",
        ),
        (
            "Case 2 · Quảng trường 13 người",
            RESULTS_DIR / "case2_crowd_plaza_annotated.jpg",
            "Kỳ vọng: 13  |  Thực tế: 13",
            "Đa tỉ lệ 640/1280px\nMin conf tăng 40.6% → 86.4%",
        ),
        (
            "Case 3 · Sảnh trống (Edge case)",
            RESULTS_DIR / "case3_empty_lobby_annotated.jpg",
            "Kỳ vọng: 0  |  Thực tế: 0",
            "0 dương tính giả trước\nghế gỗ, chậu cây, cửa kính",
        ),
        (
            "Case 4 · Đám đông lễ hội dày",
            RESULTS_DIR / "case4_dense_crowd_annotated.jpg",
            "v8n cũ: 14–15 → Mới: 29–32",
            "Chia ô 2×2 + Tiled YuNet\nBắt thêm mặt sau vai người trước",
        ),
    ]

    cw = 2.86
    cg = 0.2
    for i, (ctitle, img_path, metric, note) in enumerate(cases):
        x = 0.65 + i * (cw + cg)
        add_rect(s7, f"s7_c_{i}", x, 1.55, cw, 5.18, CARD_LIGHT, BORDER_LIGHT)
        add_text(s7, f"s7_t_{i}", x + 0.14, 1.68, cw - 0.28, 0.42, ctitle, size=12, bold=True, color=INK)
        if img_path.exists():
            s7.shapes.add_picture(str(img_path), Inches(x + 0.14), Inches(2.15), width=Inches(cw - 0.28))
        add_text(s7, f"s7_m_{i}", x + 0.14, 4.1, cw - 0.28, 0.52, metric, size=12.5, bold=True, color=TEAL_ACCENT if i < 3 else BRONZE)
        add_text(s7, f"s7_n_{i}", x + 0.14, 4.65, cw - 0.28, 1.85, note, size=11, color=MUTED, line_spacing=1.35)

    # =========================================================================
    # SLIDE 8 — 4 Vòng Kiểm chứng & Cải tiến Thuật toán (AI Suggestion Tested/Changed)
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_morph(s8)
    add_chrome(
        s8,
        8,
        total,
        "07 · KIỂM CHỨNG & SỬA GỢI Ý CỦA AI (SLIDE 8 SE005)",
        "Hành trình 4 vòng tự kiểm thử thực tế & giảm sai số thuật toán",
        "Nhóm không dùng nguyên bản code đầu do AI gợi ý mà liên tục chạy test trên ảnh thực tế để phát hiện và vá lỗi",
    )

    rounds = [
        (
            "VÒNG 1 · BẢN ĐẦU",
            "YOLOv8n @ 640px",
            "Vấn đề phát hiện:\nSót nặng trên đám đông (Case 4 chỉ đếm 14–15 người), độ tin cậy dao động mạnh phải kéo thanh Confidence liên tục.",
            "Chỉnh sửa → Nâng cấp lên YOLO11m + độ phân giải cao.",
            CARD_LIGHT,
            BORDER_LIGHT,
        ),
        (
            "VÒNG 2 · ÉP 1280px",
            "YOLO11m @ 1280px",
            "Vấn đề phát hiện:\nĐám đông tăng lên 23, nhưng test ảnh selfie 3 người bị sót em bé sát mép (tin cậy tụt từ 87.5% ở 640px xuống 11.3% ở 1280px).",
            "Chỉnh sửa → Đa tỉ lệ thích ứng: cận cảnh giữ 640px, xa mới bật 1280px.",
            CARD_LIGHT,
            BORDER_LIGHT,
        ),
        (
            "VÒNG 3 · FACE FUSION",
            "Đa tỉ lệ + YuNet đơn",
            "Vấn đề phát hiện:\nSelfie đạt 3/3 (~0.8s), nhưng ảnh quán cà phê bị đếm đúp người ngồi sau bàn (nửa thân + cả người) và sân khấu bị hàng trước giật khung hàng sau.",
            "Chỉnh sửa → Khử lồng khung cùng đỉnh đầu + thu vùng đầu 42%.",
            CARD_LIGHT,
            BORDER_LIGHT,
        ),
        (
            "VÒNG 4 · HOÀN THIỆN",
            "Tiled YuNet + Dedup",
            "Kết quả cuối cùng:\nBật YuNet chia ô phóng to (0.50) giúp ảnh sân khấu tăng từ 62 → 110 khuôn mặt (bắt cả khẩu trang), Case 4 đạt 29–32, ảnh trống vẫn 0/0!",
            "Viết 3 Regression Tests khóa chặt để không tái phát lỗi.",
            CARD_DARK,
            BRONZE,
        ),
    ]

    for i, (rtag, rtitle, prob, fix, bgc, bdc) in enumerate(rounds):
        x = 0.65 + i * 3.06
        is_d = bgc == CARD_DARK
        add_rect(s8, f"s8_r_{i}", x, 1.6, 2.86, 5.1, bgc, bdc, 1.5 if is_d else 1.0)
        add_text(s8, f"s8_tg_{i}", x + 0.18, 1.78, 2.5, 0.28, rtag, size=9.5, bold=True, color=BRONZE_LIGHT if is_d else BRONZE)
        add_text(s8, f"s8_tt_{i}", x + 0.18, 2.08, 2.5, 0.42, rtitle, size=14, bold=True, color=IVORY if is_d else INK)
        add_rect(s8, f"s8_ln_{i}", x + 0.18, 2.55, 0.7, 0.035, BRONZE, rounded=False)
        add_text(s8, f"s8_pr_{i}", x + 0.18, 2.7, 2.5, 2.2, prob, size=11.2, color=IVORY if is_d else MUTED, line_spacing=1.3)
        add_rect(s8, f"s8_fb_{i}", x + 0.15, 5.15, 2.56, 1.35, RGBColor(42, 36, 31) if is_d else CARD_SOFT, None)
        add_text(s8, f"s8_ft_{i}", x + 0.24, 5.28, 2.38, 1.15, fix, size=11, bold=True, color=BRONZE_LIGHT if is_d else TEAL_ACCENT, line_spacing=1.28)

    # =========================================================================
    # SLIDE 9 — Kiến thức Tự học, Hạn chế & Hướng Phát triển
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    add_morph(s9)
    add_chrome(
        s9,
        9,
        total,
        "08 · TỰ HỌC, ĐÁNH GIÁ & MỞ RỘNG",
        "Kiến thức tự học, Hạn chế hiện tại & Hướng phát triển",
        "Nhìn nhận khách quan điểm mạnh, giới hạn của mô hình và kế hoạch tối ưu tiếp theo",
    )

    add_rect(s9, "s9_c1", 0.65, 1.6, 3.82, 5.1, CARD_LIGHT, TEAL_ACCENT, 1.2)
    add_bullets(
        s9,
        "s9_b1",
        0.9,
        1.82,
        3.35,
        4.6,
        "Kiến thức nhóm tự tìm hiểu",
        [
            "Đóng gói ứng dụng AI chạy offline bằng Docker (Layer cache, CPU PyTorch wheel, pre-download weights).",
            "Hiểu sự khác nhau giữa vùng cảm thụ 640px và 1280px của YOLO11.",
            "Kỹ thuật Multi-Cue Fusion: ghép 1-1 khung thân YOLO và khuôn mặt YuNet theo khoảng cách hình học.",
            "Viết kiểm thử tự động FastAPI (TestClient + pytest) và WebRTC/getUserMedia trên trình duyệt.",
        ],
        head_color=TEAL_ACCENT,
        font_size=11.8,
    )

    add_rect(s9, "s9_c2", 4.75, 1.6, 3.82, 5.1, CARD_LIGHT, CRIMSON_SOFT, 1.2)
    add_bullets(
        s9,
        "s9_b2",
        5.0,
        1.82,
        3.35,
        4.6,
        "Hạn chế hiện tại (Trung thực)",
        [
            "Đám đông siêu dày hàng nghìn người nhìn từ trên cao (chỉ thấy chỏm tóc, không rõ mặt/thân) vẫn sẽ đếm thiếu.",
            "Chế độ đám đông chia ô 2×2 trên CPU mất khoảng 5–10 giây/ảnh (đánh đổi tốc độ lấy độ chính xác).",
            "Camera trực tiếp trên điện thoại qua Wi-Fi nội bộ cần HTTPS (Secure Context) — đã có nút chụp ảnh dự phòng.",
        ],
        head_color=CRIMSON_SOFT,
        font_size=11.8,
    )

    add_rect(s9, "s9_c3", 8.85, 1.6, 3.83, 5.1, CARD_DARK, BRONZE, 1.3)
    add_bullets(
        s9,
        "s9_b3",
        9.1,
        1.82,
        3.35,
        4.6,
        "Hướng phát triển tương lai",
        [
            "Kết hợp mô hình ước lượng mật độ đám đông (CSRNet / P2PNet) cho ảnh hàng nghìn người ở sân vận động.",
            "Xuất YOLO11m sang định dạng ONNX Runtime / OpenVINO lượng tử hóa INT8 để tăng tốc 2–3× trên CPU.",
            "Bổ sung Object Tracking (ByteTrack) để đếm lượt người ra/vào qua vạch kẻ trên luồng video camera.",
            "Triển khai bản demo công khai 24/7 trên Hugging Face Spaces (Docker SDK).",
        ],
        dark=True,
        font_size=11.8,
    )

    # =========================================================================
    # SLIDE 10 — Phân công Thành viên (25% × 4) & Live Demo
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    add_morph(s10)
    add_chrome(
        s10,
        10,
        total,
        "09 · PHÂN CÔNG NHÓM & DEMO TRỰC TIẾP",
        "Đóng góp từng thành viên & Kịch bản Demo trực tiếp",
        "4 thành viên chia đều trách nhiệm theo từng mô-đun phần mềm — Sẵn sàng demo ngay tại lớp",
    )

    table_shape = s10.shapes.add_table(5, 4, Inches(0.65), Inches(1.55), Inches(12.03), Inches(3.2))
    table = table_shape.table
    table.columns[0].width = Inches(2.6)
    table.columns[1].width = Inches(1.45)
    table.columns[2].width = Inches(6.73)
    table.columns[3].width = Inches(1.25)

    headers = ["Họ và tên", "MSSV", "Mô-đun & Công việc đảm nhận", "Đóng góp"]
    rows = [
        ["Nguyễn Anh Khoa", "26520919", "Phân tích bài toán, thiết kế luồng hệ thống & phát triển mô-đun AI YOLO11m + YuNet (app/detector.py)", "25%"],
        ["Trần Ngọc Quốc Khánh", "26520890", "Xây dựng Backend FastAPI (app/main.py), xử lý validation 400/413, warmup & chuẩn hóa EXIF", "25%"],
        ["Lê Gia Phúc", "26521617", "Thiết kế giao diện Minimalism (HTML/CSS/JS), tính năng Camera trực tiếp & vẽ khung <canvas>", "25%"],
        ["Phùng Hải Đăng", "26520257", "Cấu hình Docker offline, chuẩn bị 4 bộ ảnh kiểm thử, viết 11 bài pytest, báo cáo & slide thuyết trình", "25%"],
    ]

    for c_idx, htext in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = BG_DARK
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = htext
        p.font.name = FONT
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = BRONZE_LIGHT

    for r_idx, rdata in enumerate(rows, start=1):
        for c_idx, val in enumerate(rdata):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = CARD_LIGHT if r_idx % 2 == 1 else CARD_SOFT
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = FONT
            p.font.size = Pt(11.5)
            p.font.bold = c_idx in (0, 3)
            p.font.color.rgb = INK

    # Live Demo Banner
    add_rect(s10, "s10_demo", 0.65, 5.0, 12.03, 1.72, CARD_DARK, BRONZE, 1.6)
    add_text(s10, "s10_dh", 0.95, 5.18, 11.4, 0.42, "LIVE DEMO  ·  http://localhost:8000  (Chạy trực tiếp trên Docker)", size=18, bold=True, color=BRONZE_LIGHT)
    add_text(
        s10,
        "s10_db",
        0.95,
        5.65,
        11.4,
        0.95,
        "Trình tự demo:  (1) Kiểm tra docker ps  →  (2) Test 4 ảnh mẫu (4 / 13 / 0 / đám đông)  →  (3) Bật tab Camera đếm trực tiếp tại lớp!\n"
        "GitHub: https://github.com/haidang14042008-sketch/SE005-people-couting   ·   Cảm ơn thầy/cô và các bạn đã lắng nghe!",
        size=12,
        color=IVORY,
        line_spacing=1.35,
    )

    try:
        prs.save(str(OUT_PATH))
        return OUT_PATH
    except PermissionError:
        fallback = PROJECT_ROOT / "SE005_People_Counting_Presentation_10slides.pptx"
        prs.save(str(fallback))
        return fallback


if __name__ == "__main__":
    saved = build_presentation()
    print(f"Generated detailed 10-slide SE005 presentation: {saved}")
