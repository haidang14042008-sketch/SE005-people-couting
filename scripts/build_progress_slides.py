"""Generate the concise 6-slide SE005 Project Progress Report presentation (.pptx)
strictly covering all UIT rubric checkpoints:
1. Giới thiệu đồ án & Nhóm
2. Dữ liệu ở đâu? & Input / Output là gì?
3. Đã triển khai đến bước nào? (Tiến độ 100% & 4 Giai đoạn)
4. Tiến độ chi tiết từng thành viên (4 × 25%)
5. Minh chứng kết quả chạy thực tế (4 ảnh thật)
6. Khó khăn đã xử lý & Sẵn sàng bảo vệ / Live Demo
"""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

from build_slides import (
    BORDER_DARK,
    BORDER_LIGHT,
    CORAL_ACCENT,
    FONT,
    INK,
    LIGHT_MUTED,
    LIGHT_TEXT,
    MUTED,
    OCEAN_AQUA,
    OCEAN_BRIGHT,
    OCEAN_CARD_DARK,
    OCEAN_DEEP,
    OCEAN_PRIMARY,
    OCEAN_SOFT,
    PROJECT_ROOT,
    RESULTS_DIR,
    WHITE,
    add_bar,
    add_bg,
    add_card,
    add_morph,
    add_named_pic,
    add_orb,
    add_text,
    generate_ocean_backgrounds,
    set_card_content,
)

OUT_PATH = PROJECT_ROOT / "SE005_Bao_Cao_Tien_Do_Do_An.pptx"
MINT_DONE = RGBColor(16, 185, 129)


def add_progress_chrome(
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
    add_orb(slide, "!!orb_1", *orb1, line_color=OCEAN_AQUA if dark else BORDER_LIGHT, line_pt=1.3)
    add_orb(slide, "!!orb_2", *orb2, line_color=BORDER_DARK if dark else OCEAN_SOFT, line_pt=1.8)

    add_bar(slide, "!!prog_track", 0, 0, 13.333, 0.08, BORDER_DARK if dark else BORDER_LIGHT)
    add_bar(slide, "!!prog_fill", 0, 0, 13.333 * (page / total), 0.08, OCEAN_AQUA if dark else OCEAN_BRIGHT)

    add_text(slide, "!!kicker", 0.65, 0.24, 9.8, 0.28, kicker, size=10, bold=True, color=OCEAN_AQUA if dark else OCEAN_PRIMARY)
    add_text(slide, "!!title", 0.65, 0.50, 12.0, 0.54, title, size=23.5, bold=True, color=LIGHT_TEXT if dark else INK)
    add_text(slide, "!!subtitle", 0.65, 1.02, 12.0, 0.34, subtitle, size=12, color=LIGHT_MUTED if dark else MUTED)

    add_bar(slide, f"fl_{page}", 0.65, 6.96, 12.03, 0.015, BORDER_DARK if dark else BORDER_LIGHT)
    add_text(
        slide,
        f"ft_{page}",
        0.65,
        7.03,
        9.8,
        0.3,
        "SE005 · Báo cáo Tiến độ Đồ án — Đề tài #8 People Counting Web App",
        size=9.5,
        color=LIGHT_MUTED if dark else MUTED,
    )
    add_text(
        slide,
        f"fn_{page}",
        11.4,
        7.03,
        1.28,
        0.3,
        f"{page:02d} / {total:02d}",
        size=10,
        bold=True,
        color=OCEAN_AQUA if dark else OCEAN_PRIMARY,
        align=PP_ALIGN.RIGHT,
    )


def add_meter(slide, prefix: str, left: float, top: float, width: float, pct: float = 1.0, dark: bool = False) -> None:
    add_bar(slide, f"{prefix}_tr", left, top, width, 0.10, BORDER_DARK if dark else OCEAN_SOFT)
    add_bar(slide, f"{prefix}_fl", left, top, width * pct, 0.10, MINT_DONE if pct >= 1.0 else OCEAN_BRIGHT)


def build_progress_presentation() -> Path:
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
    total = 6

    # =========================================================================
    # SLIDE 1 — Bìa & Giới thiệu đồ án (Deep Ocean · 4 persistent !!cards)
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    add_bg(s1, bg_dark)
    add_orb(s1, "!!orb_1", 8.7, 0.65, 5.1, OCEAN_AQUA, 1.4)
    add_orb(s1, "!!orb_2", -1.4, 4.2, 4.4, BORDER_DARK, 1.8)
    add_bar(s1, "!!prog_track", 0, 0, 13.333, 0.08, BORDER_DARK)
    add_bar(s1, "!!prog_fill", 0, 0, 13.333 * (1 / total), 0.08, OCEAN_AQUA)

    add_bar(s1, "!!accent_bar", 0.8, 1.05, 1.45, 0.06, OCEAN_AQUA)
    add_text(s1, "!!kicker", 0.8, 1.24, 11.5, 0.32, "SE005 · BÁO CÁO TIẾN ĐỘ ĐỒ ÁN (NGẮN GỌN)", size=11.5, bold=True, color=OCEAN_AQUA)
    add_text(s1, "!!title", 0.8, 1.65, 11.7, 0.95, "People Counting Web App", size=44, bold=True, color=WHITE)
    add_text(
        s1,
        "!!subtitle",
        0.8,
        2.68,
        11.6,
        0.92,
        "Giới thiệu đồ án: Ứng dụng Web AI đếm tự động số lượng người trong ảnh đám đông & trực tiếp trên Camera\nGiải quyết bài toán đếm người thủ công tốn thời gian cho sự kiện, lớp học, hội trường — chạy 100% offline bằng Docker.",
        size=14.5,
        color=LIGHT_MUTED,
        line_spacing=1.35,
    )

    pills = [
        ("!!card_1", 0.80, "ĐỀ TÀI #8", "People Counting", OCEAN_PRIMARY, OCEAN_AQUA),
        ("!!card_2", 3.78, "TIẾN ĐỘ HIỆN TẠI", "100% Hoàn thiện", OCEAN_CARD_DARK, MINT_DONE),
        ("!!card_3", 6.76, "KIỂM THỬ", "11/11 Pytest Pass", OCEAN_CARD_DARK, BORDER_DARK),
        ("!!card_4", 9.74, "CÔNG NGHỆ", "FastAPI·YOLO11·Docker", OCEAN_CARD_DARK, BORDER_DARK),
    ]
    for cname, px, pk, ph, pfill, pbd in pills:
        c = add_card(s1, cname, px, 3.88, 2.78, 0.74, pfill, pbd, 1.2, 0.0, 0.25)
        set_card_content(c, pk, ph, [], dark=True, heading_size=12.5, center=True)

    team_card = add_card(s1, "s1_team", 0.8, 4.92, 11.72, 1.85, OCEAN_CARD_DARK, BORDER_DARK, 1.1, 0.0, 0.07)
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
    # SLIDE 2 — Dữ liệu ở đâu? & Input / Output là gì? (TRÚNG TRỌNG TÂM THẦY HỎI!)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_morph(s2, 760)
    add_progress_chrome(
        s2, bg_light, 2, total,
        "01 · NGUỒN DỮ LIỆU & ĐẶC TẢ INPUT / OUTPUT",
        "Dữ liệu lấy ở đâu? — Input & Output của hệ thống là gì?",
        "Tận dụng trọng số AI Pretrained mã nguồn mở (chạy offline) kết hợp dữ liệu ảnh kiểm thử thực tế",
        orb1=(10.2, -1.2, 4.4), orb2=(-1.5, 4.8, 4.2), dark=False,
    )
    add_bar(s2, "!!accent_bar", 0.65, 1.42, 1.2, 0.04, OCEAN_BRIGHT)

    c2_1 = add_card(s2, "!!card_1", 0.65, 1.64, 5.86, 2.46, WHITE, OCEAN_BRIGHT, 1.3)
    set_card_content(
        c2_1,
        "DỮ LIỆU MÔ HÌNH AI (PRETRAINED · KHÔNG TỰ TRAIN)",
        "Nguồn dữ liệu huấn luyện gốc của 2 mô hình",
        [
            "• YOLO11m (Ultralytics): Pretrained trên bộ dữ liệu COCO (80 lớp, ~118K ảnh), nhóm lọc riêng lớp person (classes=[0]).",
            "• OpenCV YuNet (227 KB ONNX): Pretrained trên bộ WIDER FACE để phát hiện khuôn mặt nhỏ & đeo khẩu trang.",
            "• Tải sẵn trọng số trong Docker → chạy 100% offline, không cần GPU hay API trả phí.",
        ],
        heading_size=13.8, body_size=11.2,
    )

    c2_2 = add_card(s2, "!!card_2", 0.65, 4.30, 5.86, 2.46, WHITE, BORDER_LIGHT, 1.1)
    set_card_content(
        c2_2,
        "DỮ LIỆU KIỂM THỬ & VẬN HÀNH THỰC TẾ",
        "Dữ liệu ảnh đầu vào nhóm tự thu thập & chuẩn hóa",
        [
            "• 4 ảnh test chuẩn trong test_images/: Nhóm nhỏ (4), Quảng trường (13), Sảnh trống (0), Đám đông dày (~30+).",
            "• Ảnh thực tế của nhóm: Selfie cận cảnh, quán cà phê ngồi bàn, hội trường 100+ người đeo khẩu trang.",
            "• Luồng khung hình trực tiếp từ Webcam PC & Camera điện thoại (không lưu trữ ảnh người dùng).",
        ],
        heading_size=13.8, body_size=11.2,
    )

    c2_3 = add_card(s2, "!!card_3", 6.82, 1.64, 5.86, 2.46, OCEAN_DEEP, OCEAN_AQUA, 1.4)
    set_card_content(
        c2_3,
        "ĐẦU VÀO (INPUT) · POST /api/count",
        "Người dùng đưa gì vào hệ thống?",
        [
            "• Ảnh tĩnh (JPG / PNG / WEBP / BMP, dung lượng ≤ 15 MB) tải từ máy tính/điện thoại.",
            "• Hoặc khung hình trực tiếp từ Webcam / Camera (tab Camera, gửi tự động qua getUserMedia).",
            "• Tham số tùy chọn: chế độ (auto / standard / crowd / live) & ngưỡng tin cậy Confidence (mặc định 0.30).",
        ],
        dark=True, heading_size=13.8, body_size=11.3,
    )

    c2_4 = add_card(s2, "!!card_4", 6.82, 4.30, 5.86, 2.46, OCEAN_CARD_DARK, BORDER_DARK, 1.2)
    set_card_content(
        c2_4,
        "ĐẦU RA (OUTPUT) · JSON + ẢNH VẼ KHUNG",
        "Hệ thống trả về kết quả gì?",
        [
            "• Tổng số người phát hiện (count), thời gian chạy (ms) & chiến lược quét đã dùng.",
            "• Ảnh đã vẽ khung Bounding Box (phân biệt khung thân YOLO & khung mặt YuNet) kèm nút Có khung / Ảnh gốc.",
            "• Bảng chi tiết từng người (ID, nhãn, độ tin cậy %, tọa độ x1,y1,x2,y2) hoặc mã lỗi 400/413 nếu tệp không hợp lệ.",
        ],
        dark=True, heading_size=13.8, body_size=11.2,
    )

    # =========================================================================
    # SLIDE 3 — Đã triển khai đến bước nào? (2×2 MORPHS TO 4-STEP PROGRESS!)
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_morph(s3, 760)
    add_progress_chrome(
        s3, bg_light, 3, total,
        "02 · ĐÃ TRIỂN KHAI ĐẾN BƯỚC NÀO? (TIẾN ĐỘ: 100%)",
        "Hoàn tất trọn vẹn cả 4 giai đoạn theo 14 Commits trên GitHub",
        "Từ dựng MVP, tối ưu thuật toán 4 vòng, làm Live Camera đến kiểm thử 11/11 Pytest & đóng gói Docker",
        orb1=(9.6, 3.6, 4.4), orb2=(-1.2, -1.0, 3.8), dark=False,
    )
    add_bar(s3, "!!accent_bar", 2.9, 1.42, 1.2, 0.04, OCEAN_BRIGHT)

    phases = [
        (
            "!!card_1", "BƯỚC 1 · 100% XONG", "Dựng MVP & API",
            [
                "• Xây dựng Backend FastAPI (GET /, /health, POST /api/count) + cơ chế nạp sẵn model warmup().",
                "• Dựng giao diện tải ảnh cơ bản, kiểm tra tệp lỗi HTTP 400/413.",
                "• Đóng gói Dockerfile bản đầu chạy trên localhost:8000.",
            ],
            False,
        ),
        (
            "!!card_2", "BƯỚC 2 · 100% XONG", "Tối ưu AI 4 vòng",
            [
                "• Nâng YOLOv8n → YOLO11m đa tỉ lệ 640/1280px + tự động chia ô 2×2 chồng lấp 25%.",
                "• Viết thuật toán khử đếm đúp người ngồi bàn & giữ nguyên trẻ em trước người lớn.",
                "• Ghép OpenCV YuNet chia ô phóng to (0.50) cứu mặt hàng sau & khẩu trang.",
            ],
            False,
        ),
        (
            "!!card_3", "BƯỚC 3 · 100% XONG", "Live Camera & UI Mới",
            [
                "• Thêm tab Camera đếm trực tiếp trên Webcam PC & Camera điện thoại (đổi trước/sau).",
                "• Tối ưu khóa tuần tự liveInFlight + vẽ khung <canvas> mượt không treo CPU.",
                "• Làm mới toàn bộ giao diện tối giản, dễ dùng, 1 màn hình 2 tab gọn mắt.",
            ],
            False,
        ),
        (
            "!!card_4", "BƯỚC 4 · 100% XONG", "Test, Docker & Báo cáo",
            [
                "• Viết & chạy xanh 11/11 bài Pytest (gồm 3 Regression Tests khóa lỗi thật).",
                "• Tối ưu Docker offline (PyTorch CPU wheel giảm ~2.5 GB, chạy 1 lệnh).",
                "• Hoàn tất REPORT.md, Slide thuyết trình, Kịch bản nói & 50 câu Q&A.",
            ],
            True,
        ),
    ]
    for i, (cname, k, h, lines, is_d) in enumerate(phases):
        x = 0.65 + i * 3.06
        card = add_card(s3, cname, x, 1.65, 2.86, 5.05, OCEAN_DEEP if is_d else WHITE, OCEAN_AQUA if is_d else BORDER_LIGHT, 1.5 if is_d else 1.1)
        set_card_content(card, k, h, lines, dark=is_d, kicker_color=MINT_DONE if is_d else OCEAN_PRIMARY, heading_size=14.2, body_size=11.2)
        add_meter(s3, f"s3_m{i}", x + 0.22, 6.45, 2.42, 1.0, dark=is_d)

    # =========================================================================
    # SLIDE 4 — Tiến độ 4 Thành viên (DEEP OCEAN · 4 COLS MORPH TO 2×2 GRID!)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_morph(s4, 800)
    add_progress_chrome(
        s4, bg_dark, 4, total,
        "03 · TIẾN ĐỘ PHÂN CÔNG TỪNG THÀNH VIÊN (25% × 4)",
        "Cả 4 thành viên đều hoàn thành 100% mô-đun đảm nhận",
        "Tách biệt rõ từng tầng (AI · Backend · Frontend · Docker & Test), đã tích hợp đồng bộ trên GitHub",
        orb1=(-1.0, 2.2, 5.0), orb2=(9.5, -1.2, 4.6), dark=True,
    )
    add_bar(s4, "!!accent_bar", 5.2, 1.42, 1.2, 0.04, OCEAN_AQUA)

    members = [
        (
            "!!card_1", 0.65, 1.65, "25% · 100% HOÀN THÀNH",
            "Nguyễn Anh Khoa — MSSV: 26520919",
            [
                "• Phụ trách: Phân tích bài toán & Lõi nhận diện AI (app/detector.py).",
                "• Đã xong: Pipeline 4 bước YOLO11m đa tỉ lệ + Chia ô 2×2 + Tiled YuNet.",
                "• Đã xử lý triệt để lỗi cận cảnh selfie, đếm đúp ngồi bàn & khẩu trang.",
            ],
        ),
        (
            "!!card_2", 6.82, 1.65, "25% · 100% HOÀN THÀNH",
            "Trần Ngọc Quốc Khánh — MSSV: 26520890",
            [
                "• Phụ trách: Backend FastAPI & Xử lý dữ liệu (app/main.py).",
                "• Đã xong: 3 API endpoints, lifespan warmup(), giải mã ảnh trực tiếp trên RAM.",
                "• Đã hoàn thiện validate tệp, dung lượng 15 MB, ngưỡng & chế độ (400/413).",
            ],
        ),
        (
            "!!card_3", 0.65, 4.28, "25% · 100% HOÀN THÀNH",
            "Lê Gia Phúc — MSSV: 26521617",
            [
                "• Phụ trách: Giao diện tối giản & Camera trực tiếp (app/static/).",
                "• Đã xong: UI 1 màn hình 2 tab, đối chiếu Có khung / Ảnh gốc, bảng tọa độ.",
                "• Đã xong Live Camera (getUserMedia, liveInFlight, vẽ khung <canvas> 30 FPS).",
            ],
        ),
        (
            "!!card_4", 6.82, 4.28, "25% · 100% HOÀN THÀNH",
            "Phùng Hải Đăng — MSSV: 26520257",
            [
                "• Phụ trách: Đóng gói Docker Offline, Kiểm thử tự động & Báo cáo.",
                "• Đã xong: Dockerfile, docker-compose.yml, 11/11 Pytest, 4 bộ ảnh chuẩn.",
                "• Đã xong REPORT.md, Slide thuyết trình, Kịch bản Demo & đẩy GitHub.",
            ],
        ),
    ]
    for i, (cname, mx, my, mk, mh, mlines) in enumerate(members):
        card = add_card(s4, cname, mx, my, 5.86, 2.40, OCEAN_CARD_DARK, OCEAN_AQUA if i % 2 == 1 else BORDER_DARK, 1.3)
        set_card_content(card, mk, mh, mlines, dark=True, kicker_color=MINT_DONE, heading_size=14, body_size=11.3)
        add_meter(s4, f"s4_m{i}", mx + 0.22, my + 2.18, 5.42, 1.0, dark=True)

    # Pre-stage the 4 real annotated photos right below canvas so Slide 5 FANS THEM UP!
    for i, ipath in enumerate(img_paths):
        if ipath.exists():
            add_named_pic(s4, f"!!img_case{i+1}", ipath, 0.8 + i * 3.05, 8.0, 2.55, rotation=(-4 + i * 2.5))

    # =========================================================================
    # SLIDE 5 — Minh chứng Kết quả chạy thực tế (4 REAL PHOTOS GLIDE UP!)
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_morph(s5, 820)
    add_progress_chrome(
        s5, bg_light, 5, total,
        "04 · MINH CHỨNG CHẠY THỰC TẾ (NGƯỠNG CỐ ĐỊNH 0.30)",
        "Kết quả chạy thật trên 4 tình huống từ thư mục test_images/",
        "Một mức ngưỡng cố định 0.30 hoạt động ổn định từ nhóm nhỏ, sảnh trống đến đám đông dày",
        orb1=(4.5, 4.0, 4.6), orb2=(10.4, 0.2, 3.8), dark=False,
    )
    add_bar(s5, "!!accent_bar", 8.0, 1.42, 1.2, 0.04, OCEAN_BRIGHT)

    case_specs = [
        ("!!card_1", "!!img_case1", img_paths[0], -1.6, "CASE 1 · NHÓM NHỎ", "Kỳ vọng 4 → Đạt 4/4", "Nhánh cận cảnh 640px · ~0.8s\nTin cậy: 85.3% – 93.1%"),
        ("!!card_2", "!!img_case2", img_paths[1], 1.4, "CASE 2 · QUẢNG TRƯỜNG", "Kỳ vọng 13 → Đạt 13/13", "Đa tỉ lệ 640px + 1280px\nMin conf: 40.6% → 86.4%"),
        ("!!card_3", "!!img_case3", img_paths[2], -1.4, "CASE 3 · SẢNH TRỐNG", "Kỳ vọng 0 → Đạt 0/0", "0 dương tính giả trước ghế,\ncây cảnh, cửa kính"),
        ("!!card_4", "!!img_case4", img_paths[3], 1.6, "CASE 4 · ĐÁM ĐÔNG DÀY", "v8n: 14–15 → Mới: 29–32", "Chia ô 2×2 + Tiled YuNet\nCứu mặt hàng sau & khẩu trang"),
    ]
    for i, (cname, iname, ipath, rot, k, metric, note) in enumerate(case_specs):
        x = 0.65 + i * 3.06
        card = add_card(s5, cname, x, 1.68, 2.86, 5.02, WHITE, OCEAN_BRIGHT if i == 3 else BORDER_LIGHT, 1.4 if i == 3 else 1.1, rotation=rot)
        set_card_content(card, k, "", [], heading_size=11)
        if ipath.exists():
            add_named_pic(s5, iname, ipath, x + 0.14, 2.15, 2.58, rotation=rot)
        add_text(s5, f"s5_m_{i}", x + 0.14, 3.95, 2.58, 0.55, metric, size=12, bold=True, color=OCEAN_PRIMARY if i < 3 else OCEAN_BRIGHT)
        add_text(s5, f"s5_n_{i}", x + 0.14, 4.55, 2.58, 1.8, note, size=11, color=MUTED, line_spacing=1.35)

    # =========================================================================
    # SLIDE 6 — Khó khăn đã xử lý & Chốt sẵn sàng bảo vệ (MORPH FINALE!)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_morph(s6, 800)
    add_progress_chrome(
        s6, bg_light, 6, total,
        "05 · KHÓ KHĂN ĐÃ XỬ LÝ & TRẠNG THÁI BÀN GIAO",
        "Đã khắc phục toàn bộ lỗi kỹ thuật — 100% sẵn sàng bảo vệ",
        "Toàn bộ Source Code, Docker, 11 Pytest và Báo cáo đã hoàn tất, sẵn sàng Live Demo ngay khi được yêu cầu",
        orb1=(4.6, 2.2, 5.2), orb2=(10.2, -1.2, 3.8), dark=False,
    )
    add_bar(s6, "!!accent_bar", 11.48, 1.42, 1.2, 0.04, OCEAN_BRIGHT)

    # Glide the 4 test photos cleanly off-canvas top!
    for i, ipath in enumerate(img_paths):
        if ipath.exists():
            add_named_pic(s6, f"!!img_case{i+1}", ipath, 0.8 + i * 3.05, -3.2, 2.4, rotation=0.0)

    c6_1 = add_card(s6, "!!card_1", 0.65, 1.62, 3.82, 3.38, WHITE, CORAL_ACCENT, 1.2, rotation=0.0)
    set_card_content(
        c6_1, "KHÓ KHĂN ĐÃ XỬ LÝ (AI)", "Giảm sai số qua 4 vòng",
        [
            "• Sót đám đông → YOLO11m + Chia ô 2×2.",
            "• Sót selfie 1280px → Đa tỉ lệ 640/1280px.",
            "• Đếm đúp bàn & mặt khẩu trang → Khử khung cùng đầu + Tiled YuNet (62 → 110 mặt).",
        ],
        kicker_color=CORAL_ACCENT, heading_size=13.8, body_size=11.1,
    )

    c6_2 = add_card(s6, "!!card_2", 4.75, 1.62, 3.82, 3.38, WHITE, OCEAN_BRIGHT, 1.2, rotation=0.0)
    set_card_content(
        c6_2, "KHÓ KHĂN ĐÃ XỬ LÝ (WEB/DOCKER)", "Camera mượt & Offline 100%",
        [
            "• Treo CPU khi bật Camera → Khóa liveInFlight + mode='live' trả JSON tọa độ nhẹ.",
            "• Điện thoại HTTP Wi-Fi → Thêm nút chụp ảnh dự phòng capture='environment'.",
            "• Docker nặng → PyTorch CPU wheel giảm ~2.5 GB, chạy 1 lệnh không cần mạng.",
        ],
        heading_size=13.8, body_size=11.1,
    )

    c6_3 = add_card(s6, "!!card_3", 8.85, 1.62, 3.83, 3.38, WHITE, MINT_DONE, 1.3, rotation=0.0)
    set_card_content(
        c6_3, "KIỂM KÊ BÀN GIAO (6/6 XONG)", "Đủ mọi hạng mục SE005",
        [
            "• Source Code + Docker trên GitHub (100%).",
            "• 11/11 Pytest PASS + 4 bộ ảnh test (100%).",
            "• Báo cáo REPORT.md + Slide 10 trang (100%).",
            "• Kịch bản nói 4 người + 50 câu Q&A (100%).",
        ],
        kicker_color=MINT_DONE, heading_size=13.8, body_size=11.2,
    )

    banner = add_card(s6, "!!card_4", 0.65, 5.22, 12.03, 1.56, OCEAN_DEEP, OCEAN_AQUA, 1.6, rotation=0.0)
    set_card_content(
        banner,
        "KẾ HOẠCH TIẾP THEO · SẴN SÀNG BẢO VỆ & LIVE DEMO",
        "Tổng duyệt nhóm 1 lượt (10 phút) → Trình diễn trực tiếp Docker tại http://localhost:8000",
        [
            "Lệnh chạy kiểm tra:  git clone https://github.com/haidang14042008-sketch/SE005-people-couting.git  →  docker compose up --build",
            "Cảm ơn thầy đã theo dõi báo cáo tiến độ! Nhóm rất mong nhận góp ý của thầy trước buổi bảo vệ chính thức.",
        ],
        dark=True,
        kicker_color=MINT_DONE,
        heading_size=14,
        body_size=11.1,
    )

    try:
        prs.save(OUT_PATH)
        return OUT_PATH
    except PermissionError:
        fallback = PROJECT_ROOT / "SE005_Bao_Cao_Tien_Do_Do_An_v2.pptx"
        prs.save(fallback)
        return fallback


if __name__ == "__main__":
    out = build_progress_presentation()
    print(f"Generated concise 6-slide Ocean Blue Morph progress report: {out}")
