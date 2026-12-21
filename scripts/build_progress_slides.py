"""Generate the 7-slide SE005 Project Progress Report presentation (.pptx)
in the matching Ocean Blue palette with continuous Morph choreography."""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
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
    MONO,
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
MINT_DONE = RGBColor(16, 185, 129)  # #10B981 clean ocean-emerald for 100% completed badges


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

    add_text(slide, "!!kicker", 0.65, 0.24, 9.5, 0.28, kicker, size=10, bold=True, color=OCEAN_AQUA if dark else OCEAN_PRIMARY)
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
        "SE005 · Báo cáo Tiến độ Đồ án Cuối kỳ — Đề tài #8 People Counting Web App",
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
    """Crisp progress bar track + filled bar."""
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
    total = 7

    # =========================================================================
    # SLIDE 1 — Deep Ocean Progress Report Cover (4 persistent !!cards as pills)
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    add_bg(s1, bg_dark)
    add_orb(s1, "!!orb_1", 8.7, 0.65, 5.1, OCEAN_AQUA, 1.4)
    add_orb(s1, "!!orb_2", -1.4, 4.2, 4.4, BORDER_DARK, 1.8)
    add_bar(s1, "!!prog_track", 0, 0, 13.333, 0.08, BORDER_DARK)
    add_bar(s1, "!!prog_fill", 0, 0, 13.333 * (1 / total), 0.08, OCEAN_AQUA)

    add_bar(s1, "!!accent_bar", 0.8, 1.15, 1.45, 0.06, OCEAN_AQUA)
    add_text(s1, "!!kicker", 0.8, 1.35, 11.5, 0.35, "SE005 · BÁO CÁO TIẾN ĐỘ ĐỒ ÁN CUỐI KỲ (PROGRESS REPORT)", size=11.5, bold=True, color=OCEAN_AQUA)
    add_text(s1, "!!title", 0.8, 1.80, 11.7, 1.05, "Tiến Độ: People Counting Web App", size=43, bold=True, color=WHITE)
    add_text(
        s1,
        "!!subtitle",
        0.8,
        2.88,
        11.2,
        0.72,
        "Đề tài #8 · Cập nhật hoàn thiện 100% sản phẩm, kiểm thử tự động & đóng gói Docker\nTrạng thái hiện tại: Đã hoàn tất mã nguồn, tài liệu và sẵn sàng bảo vệ + Live Demo",
        size=15,
        color=LIGHT_MUTED,
        line_spacing=1.35,
    )

    pills = [
        ("!!card_1", 0.80, "TIẾN ĐỘ TỔNG", "100% Hoàn thành", OCEAN_PRIMARY, OCEAN_AQUA),
        ("!!card_2", 3.78, "LỊCH SỬ MÃ NGUỒN", "14 Commits GitHub", OCEAN_CARD_DARK, BORDER_DARK),
        ("!!card_3", 6.76, "KIỂM THỬ TỰ ĐỘNG", "11/11 Pytest Pass", OCEAN_CARD_DARK, BORDER_DARK),
        ("!!card_4", 9.74, "BÀN GIAO", "Docker & Demo Ready", OCEAN_CARD_DARK, BORDER_DARK),
    ]
    for cname, px, pk, ph, pfill, pbd in pills:
        c = add_card(s1, cname, px, 3.92, 2.78, 0.74, pfill, pbd, 1.2, 0.0, 0.25)
        set_card_content(c, pk, ph, [], dark=True, heading_size=13, center=True)

    team_card = add_card(s1, "s1_team", 0.8, 4.95, 11.72, 1.85, OCEAN_CARD_DARK, BORDER_DARK, 1.1, 0.0, 0.07)
    set_card_content(
        team_card,
        "NHÓM THỰC HIỆN (4 THÀNH VIÊN · 25% MỖI NGƯỜI)",
        "Nguyễn Anh Khoa (26520919)   ·   Trần Ngọc Quốc Khánh (26520890)\nLê Gia Phúc (26521617)           ·   Phùng Hải Đăng (26520257)",
        ["Kho mã nguồn: https://github.com/haidang14042008-sketch/SE005-people-couting"],
        dark=True,
        heading_size=13.5,
        body_size=12,
    )

    # =========================================================================
    # SLIDE 2 — Tổng quan % Hoàn thành theo 4 Hạng mục (4 PILLS EXPAND TO 2×2!)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_morph(s2, 760)
    add_progress_chrome(
        s2, bg_light, 2, total,
        "01 · TỔNG QUAN TIẾN ĐỘ HOÀN THÀNH",
        "Đạt 100% trên cả 4 hạng mục cốt lõi của đồ án",
        "Toàn bộ yêu cầu chức năng (FR1–FR5), kiểm thử, tài liệu và đóng gói đều đã nghiệm thu",
        orb1=(10.2, -1.2, 4.4), orb2=(-1.5, 4.8, 4.2), dark=False,
    )
    add_bar(s2, "!!accent_bar", 0.65, 1.42, 1.2, 0.04, OCEAN_BRIGHT)

    overview_cards = [
        (
            "!!card_1", 0.65, 1.65, "HẠNG MỤC 01 · 100% HOÀN THÀNH",
            "Phân tích & Kiến trúc Backend FastAPI",
            [
                "• Hoàn tất đặc tả API POST /api/count, GET /health, GET /.",
                "• Cài cơ chế lifespan warmup() nạp sẵn trọng số AI vào RAM.",
                "• Kiểm tra chặt lỗi định dạng, dung lượng ≤ 15 MB (HTTP 400/413).",
            ],
            False,
        ),
        (
            "!!card_2", 6.82, 1.65, "HẠNG MỤC 02 · 100% HOÀN THÀNH",
            "Lõi AI YOLO11m Đa tỉ lệ + YuNet Fusion",
            [
                "• Chuẩn hóa EXIF + đa tỉ lệ thích ứng 640px / 1280px + chia ô 2×2.",
                "• Khử đếm đúp khung lồng cùng đỉnh đầu (_is_same_head_nested_duplicate).",
                "• Tích hợp OpenCV YuNet chia ô phóng to (0.50) bắt mặt đeo khẩu trang.",
            ],
            False,
        ),
        (
            "!!card_3", 0.65, 4.28, "HẠNG MỤC 03 · 100% HOÀN THÀNH",
            "Giao diện Tối giản & Camera Trực tiếp",
            [
                "• Thiết kế lại giao diện tối giản 2 tab: Tải ảnh & Camera.",
                "• Đếm trực tiếp Webcam PC / Camera điện thoại (mode=live, <canvas>).",
                "• Khóa tuần tự liveInFlight chống nghẽn CPU + nút chụp dự phòng HTTP.",
            ],
            False,
        ),
        (
            "!!card_4", 6.82, 4.28, "HẠNG MỤC 04 · 100% HOÀN THÀNH",
            "Docker Offline, Pytest & Hồ sơ Bảo vệ",
            [
                "• Đóng gói Docker offline nhẹ (~2.5 GB tiết kiệm nhờ PyTorch CPU wheel).",
                "• Đạt 11/11 bài Pytest (gồm 3 Regression Tests khóa lỗi thực tế).",
                "• Hoàn thiện REPORT.md, Slide thuyết trình, Kịch bản nói & 50 câu Q&A.",
            ],
            True,
        ),
    ]
    for idx, (cname, cx, cy, k, h, lines, is_d) in enumerate(overview_cards):
        card = add_card(s2, cname, cx, cy, 5.86, 2.40, OCEAN_DEEP if is_d else WHITE, OCEAN_AQUA if is_d else BORDER_LIGHT, 1.4 if is_d else 1.1)
        set_card_content(card, k, h, lines, dark=is_d, kicker_color=MINT_DONE if is_d else OCEAN_PRIMARY, heading_size=14, body_size=11.3)
        add_meter(s2, f"s2_m{idx}", cx + 0.22, cy + 2.18, 5.42, 1.0, dark=is_d)

    # =========================================================================
    # SLIDE 3 — Lộ trình 4 Giai đoạn & Mốc Git (2×2 MORPHS INTO 4-COL TIMELINE!)
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_morph(s3, 760)
    add_progress_chrome(
        s3, bg_light, 3, total,
        "02 · LỘ TRÌNH THỰC HIỆN & MỐC PHÁT TRIỂN (MILESTONES)",
        "4 Giai đoạn phát triển liên tục theo lịch sử 14 Commits GitHub",
        "Từ bản dựng MVP ban đầu đến tối ưu sai số 4 vòng, thêm Camera trực tiếp và hoàn thiện bảo vệ",
        orb1=(9.6, 3.6, 4.4), orb2=(-1.2, -1.0, 3.8), dark=False,
    )
    add_bar(s3, "!!accent_bar", 2.5, 1.42, 1.2, 0.04, OCEAN_BRIGHT)

    phases = [
        (
            "!!card_1", "GIAI ĐOẠN 1 · ĐÃ XONG", "Khởi tạo MVP & Docker",
            [
                "• Commit fc05cb7 → 0759998.",
                "• Dựng khung FastAPI, giao diện tải ảnh cơ bản và model YOLOv8n.",
                "• Chuẩn bị 4 bộ ảnh kiểm thử chuẩn, Dockerfile & phân công 4 thành viên.",
                "• Trạng thái: 100% hoàn tất.",
            ],
            False,
        ),
        (
            "!!card_2", "GIAI ĐOẠN 2 · ĐÃ XONG", "Tối ưu AI 4 vòng",
            [
                "• Commit 0777f98 → 1119027.",
                "• Nâng cấp YOLO11m đa tỉ lệ 640/1280px & chia ô 2×2 chồng lấp 25%.",
                "• Thêm khử đếm đúp ngồi bàn + Tiled YuNet (0.50) bắt mặt đeo khẩu trang.",
                "• Trạng thái: 100% hoàn tất.",
            ],
            False,
        ),
        (
            "!!card_3", "GIAI ĐOẠN 3 · ĐÃ XONG", "Live Camera & UI Mới",
            [
                "• Commit 25e5261 → 7ee1155.",
                "• Bổ sung đếm thời gian thực trên Webcam PC & Camera điện thoại.",
                "• Thiết kế lại toàn bộ giao diện tối giản gọn mắt, bỏ cảm giác rườm rà.",
                "• Trạng thái: 100% hoàn tất.",
            ],
            False,
        ),
        (
            "!!card_4", "GIAI ĐOẠN 4 · ĐÃ XONG", "Kiểm thử & Hồ sơ Bảo vệ",
            [
                "• Commit 0c2c627 → 6e66d49.",
                "• Chạy xanh 11/11 Pytest & kiểm tra lại Docker chạy offline trên cổng 8000.",
                "• Hoàn tất Slide 10 trang Ocean Blue Morph, Kịch bản nói & 50 câu hỏi ôn tập.",
                "• Trạng thái: 100% sẵn sàng.",
            ],
            True,
        ),
    ]
    for i, (cname, k, h, lines, is_d) in enumerate(phases):
        x = 0.65 + i * 3.06
        card = add_card(s3, cname, x, 1.65, 2.86, 5.05, OCEAN_DEEP if is_d else WHITE, OCEAN_AQUA if is_d else BORDER_LIGHT, 1.5 if is_d else 1.1)
        set_card_content(card, k, h, lines, dark=is_d, kicker_color=MINT_DONE if is_d else OCEAN_PRIMARY, heading_size=14.5, body_size=11.3)
        add_meter(s3, f"s3_m{i}", x + 0.22, 6.45, 2.42, 1.0, dark=is_d)

    # =========================================================================
    # SLIDE 4 — Tiến độ từng Thành viên (DEEP OCEAN · 4 COLS MORPH TO 2×2 GRID!)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_morph(s4, 800)
    add_progress_chrome(
        s4, bg_dark, 4, total,
        "03 · TIẾN ĐỘ CHI TIẾT TỪNG THÀNH VIÊN (25% × 4)",
        "Cả 4 thành viên đều hoàn thành 100% mô-đun được giao",
        "Phân công minh bạch theo mô-đun độc lập, đã tích hợp đồng bộ lên nhánh main trên GitHub",
        orb1=(-1.0, 2.2, 5.0), orb2=(9.5, -1.2, 4.6), dark=True,
    )
    add_bar(s4, "!!accent_bar", 4.5, 1.42, 1.2, 0.04, OCEAN_AQUA)

    members = [
        (
            "!!card_1", 0.65, 1.65, "25% · 100% HOÀN THÀNH",
            "Nguyễn Anh Khoa — MSSV: 26520919",
            [
                "• Phụ trách: Phân tích bài toán & Lõi nhận diện AI (app/detector.py).",
                "• Đã bàn giao: Pipeline 4 bước YOLO11m + Chia ô 2×2 + YuNet Face Fusion.",
                "• Đã tối ưu xong sai số cận cảnh, ngồi bàn và khuôn mặt đeo khẩu trang.",
            ],
        ),
        (
            "!!card_2", 6.82, 1.65, "25% · 100% HOÀN THÀNH",
            "Trần Ngọc Quốc Khánh — MSSV: 26520890",
            [
                "• Phụ trách: Backend FastAPI & Xử lý dữ liệu (app/main.py).",
                "• Đã bàn giao: 3 API endpoints, lifespan warmup(), đọc ảnh trực tiếp trên RAM.",
                "• Đã khóa chặt kiểm tra tệp lỗi / vượt dung lượng (HTTP 400 / 413).",
            ],
        ),
        (
            "!!card_3", 0.65, 4.28, "25% · 100% HOÀN THÀNH",
            "Lê Gia Phúc — MSSV: 26521617",
            [
                "• Phụ trách: Giao diện tối giản & Camera trực tiếp (app/static/).",
                "• Đã bàn giao: UI 1 màn hình 2 tab (Tải ảnh / Camera), bật tắt Có khung / Ảnh gốc.",
                "• Đã tối ưu luồng Live Camera (getUserMedia, liveInFlight, vẽ <canvas> 30 FPS).",
            ],
        ),
        (
            "!!card_4", 6.82, 4.28, "25% · 100% HOÀN THÀNH",
            "Phùng Hải Đăng — MSSV: 26520257",
            [
                "• Phụ trách: Docker Offline, Kiểm thử tự động & Báo cáo tổng hợp.",
                "• Đã bàn giao: Dockerfile, docker-compose.yml, 11/11 Pytest, 4 bộ ảnh chuẩn.",
                "• Đã đồng bộ GitHub, REPORT.md, Slide thuyết trình & Kịch bản Live Demo.",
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
    # SLIDE 5 — Minh chứng Chạy thật trên 4 Bộ ảnh (4 REAL PHOTOS GLIDE UP!)
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_morph(s5, 820)
    add_progress_chrome(
        s5, bg_light, 5, total,
        "04 · MINH CHỨNG TIẾN ĐỘ THỰC TẾ (NGƯỠNG CỐ ĐỊNH 0.30)",
        "Kết quả chạy thật trên 4 kịch bản kiểm thử chuẩn hóa",
        "Không chỉnh tay lại ngưỡng Confidence giữa các ảnh — Chứng minh thuật toán chạy ổn định thực sự",
        orb1=(4.5, 4.0, 4.6), orb2=(10.4, 0.2, 3.8), dark=False,
    )
    add_bar(s5, "!!accent_bar", 6.6, 1.42, 1.2, 0.04, OCEAN_BRIGHT)

    case_specs = [
        ("!!card_1", "!!img_case1", img_paths[0], -1.6, "CASE 1 · NHÓM NHỎ", "Đạt 4 / 4 (Chính xác 100%)", "Nhánh cận cảnh 640px · ~0.8s\nTin cậy 85.3% – 93.1%"),
        ("!!card_2", "!!img_case2", img_paths[1], 1.4, "CASE 2 · QUẢNG TRƯỜNG", "Đạt 13 / 13 (Chính xác 100%)", "Đa tỉ lệ 640px + 1280px\nMin conf tăng 40.6% → 86.4%"),
        ("!!card_3", "!!img_case3", img_paths[2], -1.4, "CASE 3 · SẢNH TRỐNG", "Đạt 0 / 0 (0 báo nhầm)", "Không nhận nhầm ghế, cây,\ncửa kính thành người"),
        ("!!card_4", "!!img_case4", img_paths[3], 1.6, "CASE 4 · ĐÁM ĐÔNG DÀY", "Tăng 14–15 → 29–32 người", "Chia ô 2×2 + Tiled YuNet\nCứu mặt hàng sau & khẩu trang"),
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
    # SLIDE 6 — Khó khăn phát sinh & Cách đã xử lý (CARDS STRAIGHTEN!)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_morph(s6, 780)
    add_progress_chrome(
        s6, bg_light, 6, total,
        "05 · KHÓ KHĂN PHÁT SINH & GIẢI PHÁP ĐÃ XỬ LÝ",
        "4 Vấn đề kỹ thuật lớn đã được phát hiện và khắc phục triệt để",
        "Mọi lỗi phát sinh trong quá trình chạy thử đều được giải quyết bằng thuật toán và khóa bằng Pytest",
        orb1=(0.4, -1.2, 4.0), orb2=(9.8, 4.2, 4.2), dark=False,
    )
    add_bar(s6, "!!accent_bar", 8.8, 1.42, 1.2, 0.04, OCEAN_BRIGHT)

    # Glide the 4 test photos cleanly off-canvas top!
    for i, ipath in enumerate(img_paths):
        if ipath.exists():
            add_named_pic(s6, f"!!img_case{i+1}", ipath, 0.8 + i * 3.05, -3.2, 2.4, rotation=0.0)

    issues = [
        (
            "!!card_1", "VẤN ĐỀ 01 · ĐÃ XỬ LÝ", "Sót đám đông & Chỉnh ngưỡng",
            [
                "• Khó khăn: Bản YOLOv8n đầu sót nặng trên đám đông (chỉ 14–15 người), phải kéo ngưỡng liên tục.",
                "• Đã khắc phục: Nâng lên YOLO11m + Chia ô 2×2 + Tiled YuNet → giữ cố định ngưỡng 0.30.",
            ],
            False,
        ),
        (
            "!!card_2", "VẤN ĐỀ 02 · ĐÃ XỬ LÝ", "Sót em bé ảnh selfie cận cảnh",
            [
                "• Khó khăn: Ép 1280px làm độ tin cậy em bé sát mép tụt từ 87.5% xuống 11.3%.",
                "• Đã khắc phục: Đa tỉ lệ thích ứng — cận cảnh giữ 640px (~0.8s), xa mới bật 1280px.",
            ],
            False,
        ),
        (
            "!!card_3", "VẤN ĐỀ 03 · ĐÃ XỬ LÝ", "Đếm đúp bàn & Mặt khẩu trang",
            [
                "• Khó khăn: Người ngồi bàn bị 2 khung lồng nhau; bạn đeo khẩu trang hàng sau bị sót.",
                "• Đã khắc phục: Khử khung cùng đỉnh đầu + vùng ghép 42% + Tiled YuNet ngưỡng 0.50 (62 → 110 mặt).",
            ],
            False,
        ),
        (
            "!!card_4", "VẤN ĐỀ 04 · ĐÃ XỬ LÝ", "Nghẽn CPU khi bật Camera",
            [
                "• Khó khăn: Gửi khung hình liên tục gây dồn request treo CPU; điện thoại qua HTTP bị chặn stream.",
                "• Đã khắc phục: Khóa tuần tự liveInFlight + mode='live' bỏ Base64 + thêm nút Chụp dự phòng.",
            ],
            True,
        ),
    ]
    for i, (cname, k, h, lines, is_d) in enumerate(issues):
        x = 0.65 + i * 3.06
        card = add_card(s6, cname, x, 1.65, 2.86, 5.05, OCEAN_DEEP if is_d else WHITE, OCEAN_AQUA if is_d else BORDER_LIGHT, 1.5 if is_d else 1.1, rotation=0.0)
        set_card_content(card, k, h, lines, dark=is_d, kicker_color=MINT_DONE if is_d else CORAL_ACCENT, heading_size=14, body_size=11.3)

    # =========================================================================
    # SLIDE 7 — Kiểm kê Bàn giao & Trạng thái Sẵn sàng Bảo vệ (MORPH FINALE!)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_morph(s7, 800)
    add_progress_chrome(
        s7, bg_light, 7, total,
        "06 · KIỂM KÊ BÀN GIAO & KẾ HOẠCH BẢO VỆ",
        "Hoàn tất 6/6 sản phẩm bàn giao — Sẵn sàng bảo vệ cuối kỳ",
        "Toàn bộ mã nguồn, Docker, kiểm thử và tài liệu đã đồng bộ lên GitHub, không còn hạng mục tồn đọng",
        orb1=(4.6, 2.2, 5.2), orb2=(10.2, -1.2, 3.8), dark=False,
    )
    add_bar(s7, "!!accent_bar", 11.48, 1.42, 1.2, 0.04, OCEAN_BRIGHT)

    # Glide !!card_1..3 cleanly out top so checklist table & !!card_4 banner take center stage!
    add_card(s7, "!!card_1", 0.65, -4.5, 3.5, 2.0, WHITE, None)
    add_card(s7, "!!card_2", 4.8, -4.5, 3.5, 2.0, WHITE, None)
    add_card(s7, "!!card_3", 9.0, -4.5, 3.5, 2.0, OCEAN_DEEP, None)

    table_shape = s7.shapes.add_table(7, 4, Inches(0.65), Inches(1.56), Inches(12.03), Inches(3.48))
    table = table_shape.table
    table.columns[0].width = Inches(3.15)
    table.columns[1].width = Inches(5.38)
    table.columns[2].width = Inches(1.85)
    table.columns[3].width = Inches(1.65)

    headers = ["Sản phẩm bàn giao", "Chi tiết nghiệm thu", "Tiến độ", "Trạng thái"]
    rows = [
        ["Mã nguồn Web App & AI", "FastAPI + YOLO11m + YuNet + UI tối giản + Live Camera trên GitHub", "100%", "Đã hoàn thành"],
        ["Đóng gói Docker Offline", "Dockerfile + docker-compose.yml chạy 1 lệnh trên localhost:8000", "100%", "Đã hoàn thành"],
        ["Kiểm thử tự động (Pytest)", "11/11 bài test PASS (gồm validation 400/413 & 3 Regression Tests)", "100%", "Đã hoàn thành"],
        ["Bộ ảnh đối chiếu thực tế", "4 ảnh đầu vào (test_images/) & 4 ảnh vẽ khung (test_results/)", "100%", "Đã hoàn thành"],
        ["Báo cáo & Slide thuyết trình", "REPORT.md + README.md + 10 Slide Ocean Blue Morph (.pptx)", "100%", "Đã hoàn thành"],
        ["Chuẩn bị bảo vệ & Q&A", "Kịch bản thuyết trình 4 người (Google Docs) + 50 câu hỏi bảo vệ", "100%", "Đã hoàn thành"],
    ]

    for c_idx, htext in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = OCEAN_DEEP
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = htext
        p.font.name = FONT
        p.font.size = Pt(11.5)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.alignment = PP_ALIGN.CENTER if c_idx >= 2 else PP_ALIGN.LEFT

    for r_idx, rdata in enumerate(rows, start=1):
        bg_c = WHITE if r_idx % 2 == 1 else OCEAN_SOFT
        for c_idx, val in enumerate(rdata):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg_c
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = FONT
            p.font.size = Pt(10.8)
            p.font.bold = c_idx in (0, 2, 3)
            if c_idx == 3:
                p.font.color.rgb = MINT_DONE
            elif c_idx == 2:
                p.font.color.rgb = OCEAN_PRIMARY
            else:
                p.font.color.rgb = INK if c_idx == 0 else MUTED
            p.alignment = PP_ALIGN.CENTER if c_idx >= 2 else PP_ALIGN.LEFT

    # !!card_4 glides into the Finale Ready Banner!
    banner = add_card(s7, "!!card_4", 0.65, 5.24, 12.03, 1.54, OCEAN_DEEP, OCEAN_AQUA, 1.6)
    set_card_content(
        banner,
        "TRẠNG THÁI CHỐT · 100% SẴN SÀNG BẢO VỆ",
        "Kế hoạch tiếp theo: Tổng duyệt nhóm 1 lượt (10 phút) → Live Demo trực tiếp trước giảng viên",
        [
            "Chạy kiểm tra nhanh:  docker compose up --build   →   http://localhost:8000   (và pytest -v: 11/11 PASS)",
            "Cảm ơn thầy đã theo dõi báo cáo tiến độ! Nhóm sẵn sàng tiếp nhận góp ý trước ngày bảo vệ chính thức.",
        ],
        dark=True,
        kicker_color=MINT_DONE,
        heading_size=14,
        body_size=11.3,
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
    print(f"Generated Ocean Blue Morph progress report: {out}")
