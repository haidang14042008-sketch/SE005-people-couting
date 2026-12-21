"""Generate the 10-slide SE005 Final Project PowerPoint presentation (.pptx)
in a crisp Ocean Blue palette with continuous @congng.184-style Morph choreography
across persistent !!cards, !!orbs, and !!photos."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from lxml import etree
from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = PROJECT_ROOT / "SE005_People_Counting_Presentation.pptx"
RESULTS_DIR = PROJECT_ROOT / "test_results"
BG_DIR = PROJECT_ROOT / "scripts" / "_slide_bg"

# Modern Ocean Blue Palette
OCEAN_DEEP = RGBColor(8, 27, 45)         # #081B2D deep sea navy
OCEAN_CARD_DARK = RGBColor(15, 42, 68)   # #0F2A44 elevated navy glass
OCEAN_PRIMARY = RGBColor(11, 99, 182)    # #0B63B6 classic ocean blue
OCEAN_BRIGHT = RGBColor(14, 165, 233)    # #0EA5E9 vibrant cerulean
OCEAN_AQUA = RGBColor(56, 189, 248)      # #38BDF8 luminous aqua
OCEAN_MIST = RGBColor(242, 247, 251)     # #F2F7FB airy sea-mist white
OCEAN_SOFT = RGBColor(224, 242, 254)     # #E0F2FE soft sky tint
WHITE = RGBColor(255, 255, 255)
INK = RGBColor(12, 34, 56)               # Deep ocean ink text
MUTED = RGBColor(82, 106, 128)           # Slate blue-gray
LIGHT_TEXT = RGBColor(238, 246, 252)
LIGHT_MUTED = RGBColor(157, 186, 212)
BORDER_LIGHT = RGBColor(199, 222, 242)
BORDER_DARK = RGBColor(36, 76, 112)
CORAL_ACCENT = RGBColor(217, 79, 92)     # Clean contrast for limitations

FONT = "Segoe UI"
MONO = "Consolas"

MC_NS = "http://schemas.openxmlformats.org/markup-compatibility/2006"
P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
P14_NS = "http://schemas.microsoft.com/office/powerpoint/2010/main"
P159_NS = "http://schemas.microsoft.com/office/powerpoint/2015/09/main"


def generate_ocean_backgrounds() -> tuple[Path, Path]:
    """Generate two bespoke, airy ocean-wave textured backgrounds (light mist & deep sea)."""
    BG_DIR.mkdir(parents=True, exist_ok=True)
    w, h = 1920, 1080
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xn, yn = xx / w, yy / h
    rng = np.random.default_rng(18)
    grain = rng.normal(0, 1.5, (h, w, 1)).astype(np.float32)

    # 1. Airy Ocean Mist Canvas
    glow1 = np.exp(-((xn - 0.85) ** 2 / 0.22 + (yn - 0.15) ** 2 / 0.26))
    glow2 = np.exp(-((xn - 0.12) ** 2 / 0.24 + (yn - 0.88) ** 2 / 0.28))
    r = 243 - glow1 * 18 - glow2 * 10
    g = 248 - glow1 * 6 - glow2 * 4
    b = 252 + glow1 * 3 + glow2 * 2
    img_light = Image.fromarray(np.clip(np.stack([r, g, b], axis=-1) + grain, 0, 255).astype(np.uint8))

    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(ov)
    for k in range(4):
        pts = [
            (x, int(h * (0.76 + 0.032 * k + 0.065 * math.sin(x / w * 2.2 * math.pi + k * 0.45))))
            for x in range(0, w + 40, 40)
        ]
        draw.line(pts, fill=(14, 165, 233, 30 - k * 5), width=2)
    img_light = Image.alpha_composite(img_light.convert("RGBA"), ov).convert("RGB")
    light_path = BG_DIR / "bg_ocean_light.jpg"
    img_light.save(light_path, quality=92)

    # 2. Deep Ocean Midnight Canvas with Cerulean Glow
    spot1 = np.exp(-((xn - 0.78) ** 2 / 0.22 + (yn - 0.25) ** 2 / 0.28))
    spot2 = np.exp(-((xn - 0.16) ** 2 / 0.24 + (yn - 0.82) ** 2 / 0.26))
    dr = 8 + spot1 * 14 + spot2 * 6
    dg = 25 + spot1 * 48 + spot2 * 28
    db = 44 + spot1 * 88 + spot2 * 56
    img_dark = Image.fromarray(np.clip(np.stack([dr, dg, db], axis=-1) + grain * 0.7, 0, 255).astype(np.uint8))

    ov_d = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ddraw = ImageDraw.Draw(ov_d)
    for k in range(4):
        pts = [
            (x, int(h * (0.18 + 0.032 * k + 0.07 * math.cos(x / w * 2.0 * math.pi + k * 0.4))))
            for x in range(0, w + 40, 40)
        ]
        ddraw.line(pts, fill=(56, 189, 248, 34 - k * 6), width=2)
    img_dark = Image.alpha_composite(img_dark.convert("RGBA"), ov_d).convert("RGB")
    dark_path = BG_DIR / "bg_ocean_deep.jpg"
    img_dark.save(dark_path, quality=92)

    return light_path, dark_path


def add_morph(slide, duration_ms: int = 750) -> None:
    """Native PowerPoint Morph (byObject) transition with smooth Fade fallback."""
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


def add_bg(slide, bg_path: Path) -> None:
    pic = slide.shapes.add_picture(str(bg_path), Inches(0), Inches(0), width=Inches(13.333), height=Inches(7.5))
    pic.name = "bg_canvas"


def add_orb(
    slide,
    name: str,
    left: float,
    top: float,
    size: float,
    line_color: RGBColor,
    line_pt: float = 1.4,
    fill_color: RGBColor | None = None,
):
    sh = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(left), Inches(top), Inches(size), Inches(size))
    sh.name = name
    if fill_color is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill_color
    sh.line.color.rgb = line_color
    sh.line.width = Pt(line_pt)
    return sh


def add_card(
    slide,
    name: str,
    left: float,
    top: float,
    width: float,
    height: float,
    fill: RGBColor,
    border: RGBColor | None = None,
    border_pt: float = 1.1,
    rotation: float = 0.0,
    radius: float = 0.06,
):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    sh.name = name
    sh.rotation = rotation
    if len(sh.adjustments) > 0:
        sh.adjustments[0] = radius
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if border is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = border
        sh.line.width = Pt(border_pt)
    return sh


def set_card_content(
    shape,
    kicker: str,
    heading: str,
    lines: list[str],
    dark: bool = False,
    kicker_color: RGBColor | None = None,
    heading_size: int = 14,
    body_size: int = 11.5,
    mono_body: bool = False,
    center: bool = False,
) -> None:
    """Put text DIRECTLY inside a named !!card so card + text glide together as ONE Morph object!"""
    tf = shape.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE if center else MSO_ANCHOR.TOP
    tf.margin_left = Inches(0.22)
    tf.margin_right = Inches(0.22)
    tf.margin_top = Inches(0.18)
    tf.margin_bottom = Inches(0.16)

    align = PP_ALIGN.CENTER if center else PP_ALIGN.LEFT
    first = True

    if kicker:
        p = tf.paragraphs[0]
        first = False
        p.alignment = align
        p.text = kicker
        p.font.name = FONT
        p.font.size = Pt(9.5)
        p.font.bold = True
        p.font.color.rgb = kicker_color or (OCEAN_AQUA if dark else OCEAN_PRIMARY)
        p.space_after = Pt(4)

    if heading:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = align
        p.text = heading
        p.font.name = FONT
        p.font.size = Pt(heading_size)
        p.font.bold = True
        p.font.color.rgb = LIGHT_TEXT if dark else INK
        p.space_after = Pt(7)

    for line in lines:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = align
        p.text = line
        p.font.name = MONO if mono_body else FONT
        p.font.size = Pt(body_size)
        p.font.color.rgb = LIGHT_TEXT if dark else (INK if mono_body else MUTED)
        p.line_spacing = 1.24
        p.space_after = Pt(5)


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
    tf.margin_left = Inches(0.03)
    tf.margin_right = Inches(0.03)
    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.text = line
        p.font.name = font_name
        p.font.size = Pt(size)
        p.font.bold = bold
        p.font.color.rgb = color
        p.line_spacing = line_spacing
        p.space_after = Pt(3)
    return tb


def add_bar(slide, name: str, left: float, top: float, width: float, height: float, color: RGBColor):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    sh.name = name
    sh.fill.solid()
    sh.fill.fore_color.rgb = color
    sh.line.fill.background()
    return sh


def add_named_pic(slide, name: str, path: Path, left: float, top: float, width: float, rotation: float = 0.0):
    pic = slide.shapes.add_picture(str(path), Inches(left), Inches(top), width=Inches(width))
    pic.name = name
    pic.rotation = rotation
    return pic


def add_chrome(
    slide,
    bg_path: Path,
    page: int,
    total: int,
    kicker: str,
    title: str,
    subtitle: str,
    orb1: tuple[float, float, float],
    orb2: tuple[float, float, float],
    dark: bool = False,
) -> None:
    add_bg(slide, bg_path)
    # Persistent orbiting ocean rings (glide smoothly across every slide via Morph!)
    add_orb(slide, "!!orb_1", *orb1, line_color=OCEAN_AQUA if dark else BORDER_LIGHT, line_pt=1.3)
    add_orb(slide, "!!orb_2", *orb2, line_color=BORDER_DARK if dark else OCEAN_SOFT, line_pt=1.8)

    # Persistent Morph progress bar
    add_bar(slide, "!!prog_track", 0, 0, 13.333, 0.08, BORDER_DARK if dark else BORDER_LIGHT)
    add_bar(slide, "!!prog_fill", 0, 0, 13.333 * (page / total), 0.08, OCEAN_AQUA if dark else OCEAN_BRIGHT)

    add_text(slide, "!!kicker", 0.65, 0.24, 9.5, 0.28, kicker, size=10, bold=True, color=OCEAN_AQUA if dark else OCEAN_PRIMARY)
    add_text(slide, "!!title", 0.65, 0.50, 12.0, 0.54, title, size=23.5, bold=True, color=LIGHT_TEXT if dark else INK)
    add_text(slide, "!!subtitle", 0.65, 1.02, 12.0, 0.34, subtitle, size=12, color=LIGHT_MUTED if dark else MUTED)

    # Footer
    add_bar(slide, f"fl_{page}", 0.65, 6.96, 12.03, 0.015, BORDER_DARK if dark else BORDER_LIGHT)
    add_text(slide, f"ft_{page}", 0.65, 7.03, 9.8, 0.3, "SE005 Final Project · #8 People Counting Web App (FastAPI · YOLO11m · YuNet · Docker)", size=9.5, color=LIGHT_MUTED if dark else MUTED)
    add_text(slide, f"fn_{page}", 11.4, 7.03, 1.28, 0.3, f"{page:02d} / {total:02d}", size=10, bold=True, color=OCEAN_AQUA if dark else OCEAN_PRIMARY, align=PP_ALIGN.RIGHT)


def build_presentation() -> Path:
    bg_light, bg_dark = generate_ocean_backgrounds()
    img_paths = [
        RESULTS_DIR / "case1_small_group_annotated.jpg",
        RESULTS_DIR / "case2_crowd_plaza_annotated.jpg",
        RESULTS_DIR / "case3_empty_lobby_annotated.jpg",
        RESULTS_DIR / "case4_dense_crowd_annotated.jpg",
    ]

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    total = 10

    # =========================================================================
    # SLIDE 1 — Deep Ocean Cover (4 persistent !!cards start as 4 clean pills!)
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    add_bg(s1, bg_dark)
    add_orb(s1, "!!orb_1", 8.6, 0.65, 5.2, OCEAN_AQUA, 1.4)
    add_orb(s1, "!!orb_2", -1.4, 4.2, 4.4, BORDER_DARK, 1.8)
    add_bar(s1, "!!prog_track", 0, 0, 13.333, 0.08, BORDER_DARK)
    add_bar(s1, "!!prog_fill", 0, 0, 13.333 * (1 / total), 0.08, OCEAN_AQUA)

    add_bar(s1, "!!accent_bar", 0.8, 1.15, 1.35, 0.06, OCEAN_AQUA)
    add_text(s1, "!!kicker", 0.8, 1.35, 11.5, 0.35, "SE005 · ĐỒ ÁN CUỐI KỲ MÔN GIỚI THIỆU NGÀNH KỸ THUẬT PHẦN MỀM", size=11.5, bold=True, color=OCEAN_AQUA)
    add_text(s1, "!!title", 0.8, 1.8, 11.7, 1.05, "People Counting Web App", size=46, bold=True, color=WHITE)
    add_text(
        s1,
        "!!subtitle",
        0.8,
        2.9,
        11.2,
        0.72,
        "Ứng dụng Web AI đếm số người trong ảnh đám đông & Camera trực tiếp\nFastAPI  ·  Pretrained YOLO11m (Đa tỉ lệ + Chia ô 2×2)  ·  OpenCV YuNet  ·  Docker",
        size=15.5,
        color=LIGHT_MUTED,
        line_spacing=1.35,
    )

    # 4 Persistent !!cards — on Slide 1 they appear as 4 crisp ocean pills; on Slides 2-10 they MORPH everywhere!
    pill_specs = [
        ("!!card_1", 0.80, "ĐỀ TÀI #8", "People Counting", OCEAN_PRIMARY, OCEAN_AQUA),
        ("!!card_2", 3.78, "AI OFFLINE", "YOLO11m + YuNet", OCEAN_CARD_DARK, BORDER_DARK),
        ("!!card_3", 6.76, "TESTING", "11/11 Pytest Pass", OCEAN_CARD_DARK, BORDER_DARK),
        ("!!card_4", 9.74, "DEPLOY", "Docker Ready", OCEAN_CARD_DARK, BORDER_DARK),
    ]
    for cname, px, pk, ph, pfill, pbd in pill_specs:
        c = add_card(s1, cname, px, 3.92, 2.78, 0.72, pfill, pbd, 1.2, 0.0, 0.25)
        set_card_content(c, pk, ph, [], dark=True, heading_size=13, center=True)

    team_card = add_card(s1, "s1_team", 0.8, 4.95, 11.72, 1.85, OCEAN_CARD_DARK, BORDER_DARK, 1.1, 0.0, 0.07)
    set_card_content(
        team_card,
        "NHÓM THỰC HIỆN (4 THÀNH VIÊN · 25% MỖI NGƯỜI)",
        "Nguyễn Anh Khoa (26520919)   ·   Trần Ngọc Quốc Khánh (26520890)\nLê Gia Phúc (26521617)           ·   Phùng Hải Đăng (26520257)",
        ["GitHub: https://github.com/haidang14042008-sketch/SE005-people-couting"],
        dark=True,
        heading_size=13.5,
        body_size=12,
    )

    # =========================================================================
    # SLIDE 2 — Bài toán, Yêu cầu & API I/O (!!card_1,2,3 EXPAND FROM PILLS!)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_morph(s2, 750)
    add_chrome(
        s2, bg_light, 2, total,
        "01 · BÀI TOÁN, NGƯỜI DÙNG & ĐẶC TẢ YÊU CẦU",
        "Bài toán thực tế, Yêu cầu chức năng & Giao tiếp Input / Output",
        "Tuân thủ One screen. One action. One result. với kiểm tra lỗi chặt chẽ",
        orb1=(10.2, -1.2, 4.4), orb2=(-1.5, 4.8, 4.2), dark=False,
    )
    add_bar(s2, "!!accent_bar", 0.65, 1.42, 1.1, 0.04, OCEAN_BRIGHT)

    c1 = add_card(s2, "!!card_1", 0.65, 1.62, 5.8, 2.42, WHITE, BORDER_LIGHT)
    set_card_content(
        c1,
        "BÀI TOÁN & NGƯỜI DÙNG MỤC TIÊU",
        "Ước lượng nhanh số người không cần đếm thủ công",
        [
            "• Đếm bằng mắt trên ảnh sự kiện/hội trường tốn thời gian, dễ sót người ở xa.",
            "• Người dùng: ban tổ chức CLB sinh viên, quản lý thư viện, hội trường, không gian công cộng.",
            "• Chạy offline trên CPU bằng Docker — không phụ thuộc API key trả phí.",
        ],
        heading_size=14, body_size=11.5,
    )

    c2 = add_card(s2, "!!card_2", 0.65, 4.24, 5.8, 2.52, WHITE, BORDER_LIGHT)
    set_card_content(
        c2,
        "YÊU CẦU CHỨC NĂNG (FR1–FR5)",
        "Gọn nhẹ nhưng đầy đủ cho Demo thực tế",
        [
            "• FR1–FR2: Upload ảnh (≤ 15 MB) & đếm trực tiếp trên Webcam/Camera điện thoại.",
            "• FR3: Chọn chế độ Tự động / Nhanh / Đám đông + thanh ngưỡng Confidence (0.30).",
            "• FR4–FR5: Trả số người + khung màu đối chiếu (Có khung/Ảnh gốc) & chặn tệp lỗi (400/413).",
        ],
        heading_size=14, body_size=11.5,
    )

    c3 = add_card(s2, "!!card_3", 6.75, 1.62, 5.93, 5.14, OCEAN_DEEP, OCEAN_BRIGHT, 1.4)
    set_card_content(
        c3,
        "ĐẶC TẢ API · POST /api/count",
        "Đầu vào (Input) & Đầu ra (Output)",
        [
            "INPUT (multipart/form-data):",
            "  file          : Ảnh (JPG/PNG/WEBP/BMP ≤ 15MB)",
            "  confidence    : 0.05 .. 0.95 (mặc định 0.30)",
            "  mode          : auto | standard | crowd | live",
            "  include_image : true | false (tăng tốc camera)",
            "",
            "OUTPUT (application/json):",
            "  count           : 13",
            "  model           : \"yolo11m.pt\"",
            "  strategy        : \"Đa tỉ lệ (640px + 1280px)\"",
            "  inference_ms    : 1502.0",
            "  detections[]    : id, label, confidence, bbox",
            "  annotated_image : \"data:image/jpeg;base64,...\"",
        ],
        dark=True, heading_size=14.5, body_size=10.5, mono_body=True,
    )

    # Park !!card_4 just below canvas so it glides UP smoothly onto Slide 3!
    add_card(s2, "!!card_4", 0.65, 7.8, 12.03, 0.78, OCEAN_SOFT, BORDER_LIGHT)

    # =========================================================================
    # SLIDE 3 — Kiến trúc 3 tầng (!!card_1,2,3 ALIGN INTO 3 COLUMNS; !!card_4 RISES!)
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_morph(s3, 750)
    add_chrome(
        s3, bg_light, 3, total,
        "02 · KIẾN TRÚC HỆ THỐNG",
        "Kiến trúc 3 tầng: Frontend — FastAPI Backend — AI Engine",
        "Tách biệt trách nhiệm (Separation of Concerns) giúp dễ bảo trì, nâng cấp model và viết test",
        orb1=(4.6, 1.8, 4.2), orb2=(10.5, 4.5, 3.6), dark=False,
    )
    add_bar(s3, "!!accent_bar", 2.0, 1.42, 1.1, 0.04, OCEAN_BRIGHT)

    t1 = add_card(s3, "!!card_1", 0.65, 1.65, 3.65, 4.05, WHITE, BORDER_LIGHT)
    set_card_content(
        t1, "TẦNG 1 · FRONTEND", "app/static/ (HTML/CSS/JS)",
        [
            "• Giao diện 1 màn hình 2 tab: Tải ảnh & Camera.",
            "• Xem trước ảnh tức thì bằng URL.createObjectURL.",
            "• Gửi FormData bất đồng bộ qua fetch POST /api/count.",
            "• Hiện ảnh Base64 hoặc vẽ khung lên <canvas> 30 FPS.",
        ],
        heading_size=14, body_size=11.5,
    )

    t2 = add_card(s3, "!!card_2", 4.84, 1.65, 3.65, 4.05, WHITE, BORDER_LIGHT)
    set_card_content(
        t2, "TẦNG 2 · BACKEND", "app/main.py (FastAPI)",
        [
            "• lifespan() gọi warmup() nạp sẵn model vào RAM 1 lần.",
            "• 3 Endpoints: GET /, GET /health, POST /api/count.",
            "• Kiểm tra định dạng, dung lượng ≤ 15 MB, ngưỡng & mode.",
            "• Giải mã ảnh trong RAM (BytesIO), không tạo file rác.",
        ],
        heading_size=14, body_size=11.5,
    )

    t3 = add_card(s3, "!!card_3", 9.03, 1.65, 3.65, 4.05, OCEAN_DEEP, OCEAN_BRIGHT, 1.4)
    set_card_content(
        t3, "TẦNG 3 · AI ENGINE", "app/detector.py",
        [
            "• Chuẩn hóa xoay EXIF cho ảnh điện thoại.",
            "• Pretrained YOLO11m lọc lớp classes=[0] (person).",
            "• Đa tỉ lệ 640/1280px + tự động chia ô 2×2.",
            "• OpenCV YuNet Face-Body 1-1 Fusion + vẽ khung Pillow.",
        ],
        dark=True, heading_size=14, body_size=11.5,
    )

    add_text(s3, "arr_3_1", 4.30, 3.35, 0.54, 0.5, "→", size=22, bold=True, color=OCEAN_BRIGHT, align=PP_ALIGN.CENTER)
    add_text(s3, "arr_3_2", 8.49, 3.35, 0.54, 0.5, "→", size=22, bold=True, color=OCEAN_BRIGHT, align=PP_ALIGN.CENTER)

    t4 = add_card(s3, "!!card_4", 0.65, 5.92, 12.03, 0.82, OCEAN_SOFT, OCEAN_BRIGHT, 1.0)
    set_card_content(
        t4, "",
        "Thiết kế Stateless & Modular: không lưu ảnh người dùng (riêng tư tuyệt đối) và nâng cấp model chỉ cần sửa gọn trong detector.py.",
        [], heading_size=12, center=True,
    )

    # =========================================================================
    # SLIDE 4 — Thuật toán AI 4 bước (ALL 4 !!cards GLIDE INTO 4-STEP PIPELINE!)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_morph(s4, 750)
    add_chrome(
        s4, bg_light, 4, total,
        "03 · THUẬT TOÁN AI CỐT LÕI",
        "Pipeline nhận diện 4 bước: Đa tỉ lệ YOLO11m + YuNet Face Fusion",
        "Kết hợp nhận diện cơ thể (body) và khuôn mặt (face) cho cả ảnh selfie cận cảnh lẫn đám đông 100+ người",
        orb1=(9.8, 3.6, 4.4), orb2=(-1.2, -1.0, 3.8), dark=False,
    )
    add_bar(s4, "!!accent_bar", 3.4, 1.42, 1.1, 0.04, OCEAN_BRIGHT)

    pipe_specs = [
        ("!!card_1", "BƯỚC 01", "EXIF & Quét 640px", [
            "• ImageOps.exif_transpose() chống xoay ảnh điện thoại.",
            "• Chạy YOLO11m ở 640px (classes=[0], iou=0.60).",
            "• Ảnh cận cảnh/selfie (< 6 người, cao ≥ 35% ảnh) → dừng ngay (~0.8s), tránh lệch vùng cảm thụ.",
        ], False),
        ("!!card_2", "BƯỚC 02", "1280px & Chia ô 2×2", [
            "• Có người nhỏ (< 35% H) hoặc ≥ 6 người → quét thêm lượt 1280px.",
            "• Đám đông dày (≥ 15 người) → cắt lưới 2×2 chồng lấp 25%, quét từng ô ở 960px để phóng to người ở xa.",
        ], False),
        ("!!card_3", "BƯỚC 03", "NMS & Khử đếm đúp", [
            "• Gộp khung đa tỉ lệ bằng NMS (IoU ≥ 0.55) & lọc mảnh vỡ sát mép cắt (touches_seam).",
            "• _is_same_head_nested_duplicate gộp khung nửa thân/toàn thân cùng đỉnh đầu, vẫn giữ trẻ em trước người lớn.",
        ], False),
        ("!!card_4", "BƯỚC 04", "YuNet Face Fusion", [
            "• OpenCV YuNet (227 KB ONNX) quét chia ô phóng to 1.5–2× (ngưỡng 0.50) bắt mặt đeo khẩu trang & hàng sau.",
            "• Ghép 1-1 gần đỉnh đầu nhất (top 42%), chỉ cộng thêm mặt chưa có khung thân.",
        ], True),
    ]
    for i, (cname, k, h, lines, is_d) in enumerate(pipe_specs):
        x = 0.65 + i * 3.06
        card = add_card(s4, cname, x, 1.65, 2.86, 5.08, OCEAN_DEEP if is_d else WHITE, OCEAN_AQUA if is_d else BORDER_LIGHT, 1.5 if is_d else 1.1)
        set_card_content(card, k, h, lines, dark=is_d, heading_size=14.5, body_size=11.4)

    # =========================================================================
    # SLIDE 5 — Giao diện & Camera trực tiếp (DEEP OCEAN MORPH! !!card_1,2 EXPAND WIDE!)
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_morph(s5, 800)
    add_chrome(
        s5, bg_dark, 5, total,
        "04 · GIAO DIỆN & CAMERA TRỰC TIẾP",
        "Giao diện Minimalism & Đếm người thời gian thực trên Camera",
        "Hỗ trợ mượt cả tải ảnh tĩnh lẫn Webcam máy tính và Camera điện thoại trước/sau",
        orb1=(-1.0, 2.2, 5.0), orb2=(9.5, -1.2, 4.6), dark=True,
    )
    add_bar(s5, "!!accent_bar", 4.8, 1.42, 1.1, 0.04, OCEAN_AQUA)

    c5_1 = add_card(s5, "!!card_1", 0.65, 1.65, 5.85, 5.08, OCEAN_CARD_DARK, BORDER_DARK, 1.2)
    set_card_content(
        c5_1, "GIAO DIỆN NGƯỜI DÙNG (UI / UX)", "Thiết kế tối giản, tập trung vào kết quả",
        [
            "• 1 màn hình duy nhất với thanh chuyển tab pill nổi ở giữa: [ Tải ảnh ] | [ Camera ].",
            "• 3 nút chọn chế độ dạng pill: Tự động · Nhanh · Đám đông + thanh Confidence mặc định 0.30.",
            "• Nút bật/tắt [ Có khung / Ảnh gốc ] ngay trên ảnh để giảng viên đối chiếu tức thì.",
            "• Phân biệt màu khung giữa YOLO (cơ thể) & YuNet (khuôn mặt) kèm bảng tọa độ chi tiết.",
        ],
        dark=True, heading_size=15, body_size=12,
    )

    c5_2 = add_card(s5, "!!card_2", 6.82, 1.65, 5.86, 5.08, OCEAN_CARD_DARK, OCEAN_AQUA, 1.6)
    set_card_content(
        c5_2, "CAMERA TRỰC TIẾP · MODE = LIVE", "Tối ưu độ trễ cho CPU & Điện thoại",
        [
            "• Mở webcam PC & camera điện thoại qua HTML5 getUserMedia() (có nút Đổi trước/sau).",
            "• Vòng lặp tuần tự với khóa liveInFlight: xử lý xong khung trước + nghỉ 120 ms mới gửi khung sau → không treo CPU.",
            "• Gửi mode='live' & include_image='false' (chạy 640px + YuNet, trả JSON tọa độ nhẹ không nén Base64).",
            "• Vẽ khung mượt trực tiếp lên <canvas> khớp tỷ lệ object-fit: contain đè lên video 30 FPS.",
            "• Có nút 'Chụp phân tích' và nút dự phòng capture='environment' khi điện thoại dùng HTTP Wi-Fi.",
        ],
        dark=True, heading_size=15, body_size=11.8,
    )

    # Park !!card_3 & !!card_4 off-canvas right ready to sweep into Slide 6!
    add_card(s5, "!!card_3", 13.9, 1.65, 5.5, 5.0, OCEAN_DEEP, OCEAN_AQUA)
    add_card(s5, "!!card_4", 14.2, 5.5, 3.0, 1.2, OCEAN_CARD_DARK, BORDER_DARK)

    # =========================================================================
    # SLIDE 6 — Mã nguồn, Pytest (11/11) & Docker (!!card_1,2 STACK LEFT; !!card_3 SWEEPS RIGHT!)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_morph(s6, 750)
    add_chrome(
        s6, bg_light, 6, total,
        "05 · KỸ THUẬT PHẦN MỀM, KIỂM THỬ & DOCKER",
        "Cấu trúc mã nguồn, 11 bài kiểm thử Pytest & Docker Offline",
        "Đảm bảo chạy giống hệt nhau trên mọi máy tính chỉ với 3 lệnh terminal",
        orb1=(9.6, -1.0, 4.2), orb2=(-1.2, 4.4, 4.0), dark=False,
    )
    add_bar(s6, "!!accent_bar", 6.2, 1.42, 1.1, 0.04, OCEAN_BRIGHT)

    c6_1 = add_card(s6, "!!card_1", 0.65, 1.62, 5.85, 2.46, WHITE, BORDER_LIGHT)
    set_card_content(
        c6_1, "CẤU TRÚC DỰ ÁN", "Tổ chức rõ ràng theo mô-đun",
        [
            "app/          main.py · detector.py · static/(html,css,js)",
            "models/       face_detection_yunet_2023mar.onnx (227 KB)",
            "tests/        test_api.py (11 bài kiểm thử pytest)",
            "scripts/      run_test_cases.py · build_slides.py",
            "test_images/  4 ảnh chuẩn + test_results/ ảnh đã vẽ khung",
            "Docker        Dockerfile · docker-compose.yml",
        ],
        heading_size=13.5, body_size=10.2, mono_body=True,
    )

    c6_2 = add_card(s6, "!!card_2", 0.65, 4.28, 5.85, 2.48, WHITE, OCEAN_BRIGHT, 1.3)
    set_card_content(
        c6_2, "KIỂM THỬ TỰ ĐỘNG · PYTEST", "11 / 11 Test Cases PASSED",
        [
            "• Endpoints: GET /, GET /health, POST /api/count (auto & live).",
            "• Validation: chặn tệp text (400), confidence=1.5 (400), mode sai (400), ảnh trắng → 0.",
            "• 3 Regression Tests khóa chặt lỗi thực tế: người ngồi sau bàn, trẻ nhỏ trước người lớn, sân khấu nhiều hàng.",
        ],
        heading_size=13.5, body_size=11.4,
    )

    c6_3 = add_card(s6, "!!card_3", 6.8, 1.62, 5.88, 5.14, OCEAN_DEEP, OCEAN_AQUA, 1.4)
    set_card_content(
        c6_3, "ĐÓNG GÓI DOCKER CHẠY OFFLINE", "Tối ưu tốc độ & dung lượng Image",
        [
            "• Ảnh nền python:3.11-slim + libgl1, libglib2.0-0 cho OpenCV.",
            "• Cài PyTorch CPU wheel trước → giảm ~2.5 GB CUDA không dùng tới.",
            "• Tận dụng Docker Layer Cache (COPY requirements.txt trước app/) → sửa code rebuild chỉ mất ~2 giây.",
            "• Tải sẵn yolo11m.pt & YuNet lúc build → chạy offline hoàn toàn.",
            "",
            "3 lệnh chạy thử từ GitHub:",
            "  git clone https://github.com/haidang14042008-sketch/SE005-people-couting.git",
            "  cd SE005-people-couting",
            "  docker compose up --build   →   http://localhost:8000",
        ],
        dark=True, heading_size=14, body_size=10.8,
    )

    # Pre-stage !!card_4 + the 4 REAL annotated test photos right below canvas so Slide 7 FANS THEM UP!
    add_card(s6, "!!card_4", 9.8, 7.8, 2.86, 4.8, WHITE, BORDER_LIGHT, rotation=4.0)
    for i, ipath in enumerate(img_paths):
        if ipath.exists():
            add_named_pic(s6, f"!!img_case{i+1}", ipath, 0.8 + i * 3.05, 8.0, 2.55, rotation=(-4 + i * 2.5))

    # =========================================================================
    # SLIDE 7 — 4 Kết quả Kiểm thử Thực tế (4 PHOTOS + 4 CARDS GLIDE UP & TILT!)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_morph(s7, 820)
    add_chrome(
        s7, bg_light, 7, total,
        "06 · KẾT QUẢ KIỂM THỬ THỰC TẾ (NGƯỠNG CỐ ĐỊNH = 0.30)",
        "Đối chiếu Input, Kỳ vọng & Kết quả chạy thật trên 4 tình huống",
        "Một mức ngưỡng cố định 0.30 hoạt động ổn định từ ảnh nhóm nhỏ, quảng trường, sảnh trống đến đám đông dày",
        orb1=(4.5, 4.0, 4.6), orb2=(10.4, 0.2, 3.8), dark=False,
    )
    add_bar(s7, "!!accent_bar", 7.6, 1.42, 1.1, 0.04, OCEAN_BRIGHT)

    case_specs = [
        ("!!card_1", "!!img_case1", img_paths[0], -1.8, "CASE 1 · NHÓM NHỎ", "Kỳ vọng 4 → Thực tế: 4", "Cận cảnh 640px · ~0.8s\nTin cậy: 85.3% – 93.1%"),
        ("!!card_2", "!!img_case2", img_paths[1], 1.5, "CASE 2 · QUẢNG TRƯỜNG", "Kỳ vọng 13 → Thực tế: 13", "Đa tỉ lệ 640/1280px\nMin conf: 40.6% → 86.4%"),
        ("!!card_3", "!!img_case3", img_paths[2], -1.5, "CASE 3 · SẢNH TRỐNG", "Kỳ vọng 0 → Thực tế: 0", "0 dương tính giả trước\nghế gỗ, cây cảnh, cửa kính"),
        ("!!card_4", "!!img_case4", img_paths[3], 1.8, "CASE 4 · ĐÁM ĐÔNG DÀY", "v8n: 14–15 → Mới: 29–32", "Chia ô 2×2 + Tiled YuNet\nBắt cả mặt sau vai người trước"),
    ]
    for i, (cname, iname, ipath, rot, k, metric, note) in enumerate(case_specs):
        x = 0.65 + i * 3.06
        card = add_card(s7, cname, x, 1.68, 2.86, 5.02, WHITE, OCEAN_BRIGHT if i == 3 else BORDER_LIGHT, 1.4 if i == 3 else 1.1, rotation=rot)
        set_card_content(card, k, "", [], heading_size=11)
        if ipath.exists():
            add_named_pic(s7, iname, ipath, x + 0.14, 2.15, 2.58, rotation=rot)
        add_text(s7, f"s7_m_{i}", x + 0.14, 3.95, 2.58, 0.55, metric, size=12.5, bold=True, color=OCEAN_PRIMARY if i < 3 else OCEAN_BRIGHT)
        add_text(s7, f"s7_n_{i}", x + 0.14, 4.55, 2.58, 1.8, note, size=11, color=MUTED, line_spacing=1.35)

    # =========================================================================
    # SLIDE 8 — 4 Vòng Cải tiến Thuật toán (4 TILTED CARDS STRAIGHTEN TO TIMELINE!)
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_morph(s8, 780)
    add_chrome(
        s8, bg_light, 8, total,
        "07 · KIỂM CHỨNG & SỬA GỢI Ý CỦA AI (SLIDE 8 SE005)",
        "Hành trình 4 vòng kiểm thử thực tế & giảm sai số thuật toán",
        "Mỗi vòng cải tiến đều xuất phát từ lỗi thật khi chạy trên ảnh thực tế của nhóm",
        orb1=(0.4, -1.2, 4.0), orb2=(9.8, 4.2, 4.2), dark=False,
    )
    add_bar(s8, "!!accent_bar", 9.0, 1.42, 1.1, 0.04, OCEAN_BRIGHT)

    # Glide the 4 test photos cleanly off-canvas top!
    for i, ipath in enumerate(img_paths):
        if ipath.exists():
            add_named_pic(s8, f"!!img_case{i+1}", ipath, 0.8 + i * 3.05, -3.2, 2.4, rotation=0.0)

    rounds = [
        ("!!card_1", "VÒNG 1 · GỢI Ý AI", "YOLOv8n @ 640px", [
            "• Lỗi gặp: Sót nặng trên đám đông (Case 4 chỉ 14–15 người), phải kéo ngưỡng Confidence liên tục.",
            "• Hướng sửa: Nâng cấp lên YOLO11m + tăng độ phân giải suy luận.",
        ], False),
        ("!!card_2", "VÒNG 2 · ÉP 1280px", "YOLO11m @ 1280px", [
            "• Lỗi gặp: Đám đông tăng lên 23, nhưng test ảnh selfie 3 người bị sót em bé sát mép (tin cậy tụt 87.5% → 11.3%).",
            "• Hướng sửa: Đa tỉ lệ thích ứng — cận cảnh giữ 640px, xa mới bật 1280px.",
        ], False),
        ("!!card_3", "VÒNG 3 · FACE FUSION", "Đa tỉ lệ + YuNet đơn", [
            "• Lỗi gặp: Selfie đạt 3/3 (~0.8s), nhưng ảnh quán cà phê đếm đúp người ngồi bàn & sân khấu bị giật khung hàng sau.",
            "• Hướng sửa: Khử lồng khung cùng đỉnh đầu + thu vùng đầu còn 42%.",
        ], False),
        ("!!card_4", "VÒNG 4 · HOÀN THIỆN", "Tiled YuNet + Dedup", [
            "• Kết quả: YuNet chia ô phóng to (0.50) đưa ảnh sân khấu từ 62 → 110 khuôn mặt (bắt cả khẩu trang), Case 4 lên 29–32, ảnh trống vẫn 0/0!",
            "• Khóa chặt bằng 3 Regression Tests trong pytest.",
        ], True),
    ]
    for i, (cname, k, h, lines, is_d) in enumerate(rounds):
        x = 0.65 + i * 3.06
        card = add_card(s8, cname, x, 1.65, 2.86, 5.05, OCEAN_DEEP if is_d else WHITE, OCEAN_AQUA if is_d else BORDER_LIGHT, 1.5 if is_d else 1.1, rotation=0.0)
        set_card_content(card, k, h, lines, dark=is_d, heading_size=14, body_size=11.4)

    # =========================================================================
    # SLIDE 9 — Tự học, Hạn chế & Hướng phát triển (4 CARDS MORPH TO 3 COLUMNS!)
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    add_morph(s9, 750)
    add_chrome(
        s9, bg_light, 9, total,
        "08 · TỰ HỌC, ĐÁNH GIÁ & HƯỚNG PHÁT TRIỂN",
        "Kiến thức tự học, Hạn chế trung thực & Kế hoạch mở rộng",
        "Đánh giá rõ điểm mạnh, giới hạn của Object Detection và giải pháp nâng cấp tiếp theo",
        orb1=(8.6, 3.6, 4.8), orb2=(-1.0, 0.4, 3.8), dark=False,
    )
    add_bar(s9, "!!accent_bar", 10.4, 1.42, 1.1, 0.04, OCEAN_BRIGHT)

    c9_1 = add_card(s9, "!!card_1", 0.65, 1.65, 3.82, 5.05, WHITE, OCEAN_PRIMARY, 1.3)
    set_card_content(
        c9_1, "TỰ TÌM HIỂU (INDEPENDENT LEARNING)", "Kiến thức mới nhóm rút ra",
        [
            "• Đóng gói Docker offline (Layer cache, PyTorch CPU wheel, tải sẵn trọng số).",
            "• Hiểu vùng cảm thụ (Receptive Field) 640px vs 1280px của YOLO11.",
            "• Multi-Cue Fusion: ghép 1-1 khung thân YOLO + khuôn mặt YuNet theo hình học.",
            "• Viết test tự động FastAPI (pytest) và xử lý luồng Camera HTML5.",
        ],
        heading_size=14.5, body_size=11.6,
    )

    c9_2 = add_card(s9, "!!card_2", 4.75, 1.65, 3.82, 5.05, WHITE, CORAL_ACCENT, 1.3)
    set_card_content(
        c9_2, "HẠN CHẾ HIỆN TẠI (TRUNG THỰC)", "Giới hạn cần cải thiện",
        [
            "• Đám đông hàng nghìn người góc trên cao (chỉ thấy chấm tóc, không lộ mặt/thân) vẫn đếm thiếu.",
            "• Chế độ đám đông chia ô 2×2 chạy trên CPU tốn ~5–10 giây/ảnh.",
            "• Camera trực tiếp trên điện thoại qua Wi-Fi nội bộ cần HTTPS (đã có nút chụp dự phòng).",
        ],
        kicker_color=CORAL_ACCENT, heading_size=14.5, body_size=11.8,
    )

    c9_3 = add_card(s9, "!!card_3", 8.85, 1.65, 3.83, 5.05, OCEAN_DEEP, OCEAN_AQUA, 1.4)
    set_card_content(
        c9_3, "HƯỚNG PHÁT TRIỂN TIẾP THEO", "Nâng cấp cho quy mô thực tế",
        [
            "• Kết hợp mô hình ước lượng mật độ đám đông (CSRNet / P2PNet) cho ảnh sân vận động.",
            "• Xuất YOLO11m sang ONNX Runtime / OpenVINO INT8 tăng tốc 2–3× trên CPU.",
            "• Thêm Object Tracking (ByteTrack) đếm người ra/vào qua vạch kẻ trên video.",
            "• Deploy bản demo 24/7 trên Hugging Face Spaces (Docker SDK).",
        ],
        dark=True, heading_size=14.5, body_size=11.6,
    )

    # Park !!card_4 neatly below canvas so it RISES & EXPANDS into the Live Demo Hero Banner on Slide 10!
    add_card(s9, "!!card_4", 0.65, 7.8, 12.03, 1.72, OCEAN_DEEP, OCEAN_AQUA, 1.6)

    # =========================================================================
    # SLIDE 10 — Phân công Thành viên (25% × 4) & LIVE DEMO BANNER (MORPH FINALE!)
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    add_morph(s10, 800)
    add_chrome(
        s10, bg_light, 10, total,
        "09 · PHÂN CÔNG NHÓM & DEMO TRỰC TIẾP",
        "Đóng góp từng thành viên (25% × 4) & Kịch bản Live Demo",
        "Mỗi thành viên phụ trách trọn vẹn một mô-đun — Sẵn sàng demo ngay tại lớp trên Docker",
        orb1=(4.6, 2.2, 5.2), orb2=(10.2, -1.2, 3.8), dark=False,
    )
    add_bar(s10, "!!accent_bar", 11.58, 1.42, 1.1, 0.04, OCEAN_BRIGHT)

    # Glide !!card_1..3 cleanly out top so table & !!card_4 demo banner take center stage!
    add_card(s10, "!!card_1", 0.65, -4.5, 3.5, 2.0, WHITE, None)
    add_card(s10, "!!card_2", 4.8, -4.5, 3.5, 2.0, WHITE, None)
    add_card(s10, "!!card_3", 9.0, -4.5, 3.5, 2.0, OCEAN_DEEP, None)

    table_shape = s10.shapes.add_table(5, 4, Inches(0.65), Inches(1.58), Inches(12.03), Inches(3.22))
    table = table_shape.table
    table.columns[0].width = Inches(2.55)
    table.columns[1].width = Inches(1.45)
    table.columns[2].width = Inches(6.78)
    table.columns[3].width = Inches(1.25)

    headers = ["Họ và tên", "MSSV", "Mô-đun & Công việc đảm nhận", "Đóng góp"]
    rows = [
        ["Nguyễn Anh Khoa", "26520919", "Phân tích bài toán, thiết kế luồng hệ thống & phát triển mô-đun AI YOLO11m + YuNet (app/detector.py)", "25%"],
        ["Trần Ngọc Quốc Khánh", "26520890", "Xây dựng Backend FastAPI (app/main.py), xử lý validation 400/413, warmup & chuẩn hóa EXIF", "25%"],
        ["Lê Gia Phúc", "26521617", "Thiết kế giao diện tối giản (HTML/CSS/JS), tính năng Camera trực tiếp & vẽ khung <canvas>", "25%"],
        ["Phùng Hải Đăng", "26520257", "Cấu hình Docker offline, chuẩn bị 4 bộ ảnh kiểm thử, viết 11 bài pytest, báo cáo & slide thuyết trình", "25%"],
    ]

    for c_idx, htext in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = OCEAN_DEEP
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = htext
        p.font.name = FONT
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = OCEAN_AQUA

    for r_idx, rdata in enumerate(rows, start=1):
        for c_idx, val in enumerate(rdata):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if r_idx % 2 == 1 else OCEAN_MIST
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = FONT
            p.font.size = Pt(11.5)
            p.font.bold = c_idx in (0, 3)
            p.font.color.rgb = OCEAN_PRIMARY if c_idx == 3 else INK

    # !!card_4 GLIDES UP into the glowing Deep Ocean Live Demo banner!
    demo = add_card(s10, "!!card_4", 0.65, 5.02, 12.03, 1.72, OCEAN_DEEP, OCEAN_AQUA, 1.6)
    set_card_content(
        demo,
        "SẴN SÀNG TRÌNH CHIẾU TRỰC TIẾP",
        "LIVE DEMO  ·  http://localhost:8000  (Chạy bằng Docker)",
        [
            "Trình tự demo:  (1) Kiểm tra docker ps  →  (2) Test 4 ảnh mẫu (4 / 13 / 0 / đám đông)  →  (3) Bật tab Camera đếm trực tiếp tại lớp!",
            "GitHub: https://github.com/haidang14042008-sketch/SE005-people-couting   ·   Cảm ơn thầy/cô và các bạn đã lắng nghe!",
        ],
        dark=True, heading_size=17, body_size=11.8,
    )

    try:
        prs.save(str(OUT_PATH))
        return OUT_PATH
    except PermissionError:
        fallback = PROJECT_ROOT / "SE005_People_Counting_Presentation_Ocean_Morph.pptx"
        prs.save(str(fallback))
        return fallback


if __name__ == "__main__":
    saved = build_presentation()
    print(f"Generated Ocean Blue Morph presentation: {saved}")
