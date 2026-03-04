"""
facebook_ui.py  –  Giao diện đồ họa cho Facebook & Website Scraper
Sử dụng PyQt6.
"""

import sys
import os
import json
import time
import re
import requests
from datetime import datetime, date

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QTextEdit, QComboBox, QSpinBox,
    QTabWidget, QProgressBar, QGroupBox, QMessageBox, QFrame,
    QSizePolicy, QCheckBox, QDateEdit,
)
from PyQt6.QtCore import QThread, pyqtSignal, Qt, QDate
from PyQt6.QtGui import QFont, QTextCursor

# ─── Scraper imports ─────────────────────────────────────────────────────────
from main import (
    extract_user_id_from_url, extract_group_id_from_url,
    extract_post_id_from_url, fetch_comments_for_post, save_post_data,
)
from post_scraper import fetch_posts as fetch_page_posts
from group_post_scraper_v2 import fetch_posts as fetch_group_posts
import post_scraper
import group_post_scraper_v2
import single_post_image


# ─── Style constants ─────────────────────────────────────────────────────────

APP_STYLESHEET = """
QMainWindow, QWidget {
    background-color: #f0f2f5;
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 13px;
    color: #1c1e21;
}

QTabWidget::pane {
    border: 1px solid #dddfe2;
    border-radius: 6px;
    background: #ffffff;
    padding: 8px;
}

QTabBar::tab {
    background: #e4e6ea;
    color: #606770;
    padding: 9px 18px;
    margin-right: 2px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    font-weight: 600;
    font-size: 13px;
}

QTabBar::tab:selected {
    background: #1877f2;
    color: #ffffff;
}

QTabBar::tab:hover:!selected {
    background: #d8dadf;
    color: #1c1e21;
}

QGroupBox {
    background: #ffffff;
    border: 1px solid #dddfe2;
    border-radius: 8px;
    margin-top: 10px;
    padding: 14px 10px 10px 10px;
    font-weight: 600;
    font-size: 13px;
    color: #1c1e21;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 6px 0 6px;
    background: #ffffff;
    color: #1877f2;
    font-weight: 700;
}

QLineEdit, QTextEdit {
    background: #f7f8fa;
    border: 1px solid #ccd0d5;
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 13px;
    color: #1c1e21;
}

QLineEdit:focus, QTextEdit:focus {
    border: 1.5px solid #1877f2;
    background: #fff;
}

QComboBox {
    background: #f7f8fa;
    border: 1px solid #ccd0d5;
    border-radius: 6px;
    padding: 5px 10px;
    font-size: 13px;
    min-width: 160px;
}

QComboBox:hover { border: 1px solid #1877f2; }
QComboBox::drop-down { border: none; width: 24px; }

QSpinBox, QDateEdit {
    background: #f7f8fa;
    border: 1px solid #ccd0d5;
    border-radius: 6px;
    padding: 5px 8px;
    font-size: 13px;
    min-width: 120px;
}

QSpinBox:focus, QDateEdit:focus {
    border: 1.5px solid #1877f2;
    background: #fff;
}

QPushButton {
    border-radius: 6px;
    padding: 9px 20px;
    font-size: 13px;
    font-weight: 600;
    border: none;
}

QPushButton:disabled {
    background: #bec3c9 !important;
    color: #ffffff !important;
}

QPushButton#stopBtn {
    background-color: #fa3e3e;
    color: #ffffff;
}
QPushButton#stopBtn:hover { background-color: #e02020; }

QProgressBar {
    border: none;
    border-radius: 5px;
    background: #e4e6ea;
    height: 10px;
    text-align: center;
    font-size: 11px;
    color: #1c1e21;
}
QProgressBar::chunk {
    background: #1877f2;
    border-radius: 5px;
}

QLabel#headerTitle {
    color: #1877f2;
    font-size: 22px;
    font-weight: 700;
    padding: 8px 0;
}

QLabel#statusLabel {
    color: #606770;
    font-size: 12px;
}

QCheckBox {
    font-size: 13px;
    spacing: 6px;
}
QCheckBox::indicator {
    width: 16px; height: 16px;
    border: 1px solid #ccd0d5;
    border-radius: 3px;
    background: #f7f8fa;
}
QCheckBox::indicator:checked {
    background: #1877f2;
    border-color: #1877f2;
}
"""

BTN_BLUE   = "QPushButton { background:#1877f2; color:#fff; } QPushButton:hover { background:#166fe5; }"
BTN_GREEN  = "QPushButton { background:#42b72a; color:#fff; } QPushButton:hover { background:#36a420; }"
BTN_ORANGE = "QPushButton { background:#f7961e; color:#fff; } QPushButton:hover { background:#e5880c; }"
BTN_PURPLE = "QPushButton { background:#7c3aed; color:#fff; } QPushButton:hover { background:#6d28d9; }"
BTN_CLEAR  = "QPushButton { background:#e4e6ea; color:#1c1e21; } QPushButton:hover { background:#ccd0d5; }"


# ─── Background scraper thread ───────────────────────────────────────────────

class ScraperThread(QThread):
    log_signal      = pyqtSignal(str)
    progress_signal = pyqtSignal(int, int)   # (current, total)
    finished_signal = pyqtSignal(bool, str)  # (success, message)

    def __init__(self, scraper_type: str, params: dict):
        super().__init__()
        self.scraper_type = scraper_type
        self.params = params
        self._stop = False

    def log(self, msg: str):
        self.log_signal.emit(msg)

    def stop(self):
        self._stop = True

    # ── Dispatch ─────────────────────────────────────────────────────────────

    def run(self):
        try:
            if self.scraper_type == "simple_post":
                self.scrape_simple_post()
            elif self.scraper_type == "page_posts":
                self.scrape_page_posts()
            elif self.scraper_type == "group_posts":
                self.scrape_group_posts()
            elif self.scraper_type == "website":
                self.scrape_website_posts()
            else:
                self.finished_signal.emit(False, "Loại scraper không hợp lệ")
        except Exception as e:
            self.finished_signal.emit(False, f"Lỗi: {e}")

    # ── Simple post ──────────────────────────────────────────────────────────

    def scrape_simple_post(self):
        urls = self.params["urls"]
        output_format = self.params.get("output_format", "json")
        total = len(urls)
        self.progress_signal.emit(0, total)

        for i, url in enumerate(urls, 1):
            if self._stop:
                break
            self.log(f"\n[{i}/{total}] Xử lý URL: {url}")
            post_id = extract_post_id_from_url(url)
            if not post_id:
                self.log("  ✗ Không lấy được Post ID từ URL này")
                self.progress_signal.emit(i, total)
                continue
            self.log(f"  Post ID: {post_id}")
            try:
                self.log("  Đang tải bình luận…")
                comments, post_info = fetch_comments_for_post(post_id)
                image_urls = []
                if post_info and post_info.get("media_id"):
                    media_id = post_info["media_id"]
                    self.log("  Đang thu thập link ảnh…")
                    try:
                        current_node, visited = media_id, set()
                        while current_node and current_node not in visited:
                            visited.add(current_node)
                            payload = single_post_image.build_payload(current_node, post_id)
                            r = requests.post(
                                single_post_image.GRAPHQL_URL,
                                headers=single_post_image.HEADERS,
                                data=payload,
                                proxies=single_post_image.PROXIES,
                            )
                            cleaned_blocks = single_post_image.process_raw_graphql(r.text)
                            if not cleaned_blocks:
                                break
                            image_url = next_node = None
                            for block in cleaned_blocks:
                                if not image_url and "currMedia" in block:
                                    image_url = block["currMedia"].get("image", {}).get("uri")
                                if not next_node and block.get("nextMediaAfterNodeId"):
                                    next_node = block["nextMediaAfterNodeId"].get("id")
                            if image_url:
                                image_urls.append(image_url)
                            current_node = next_node
                        self.log(f"  ✓ Tìm thấy {len(image_urls)} ảnh")
                    except Exception as e:
                        self.log(f"  ⚠ Lỗi thu thập ảnh: {e}")

                post_data = {
                    "post_id": post_id, "type": "simple_post",
                    "post_info": post_info, "image_urls": image_urls,
                }
                save_post_data("simple_post", post_id, post_data, comments, output_format)
                self.log(f"  ✓ Đã lưu → simple_post/{post_id}/{post_id}.{output_format}")
            except Exception as e:
                self.log(f"  ✗ Lỗi xử lý bài {post_id}: {e}")
            self.progress_signal.emit(i, total)
            time.sleep(1)

        self.finished_signal.emit(True, f"Hoàn thành: đã xử lý {total} bài viết")

    # ── Page posts ───────────────────────────────────────────────────────────

    def scrape_page_posts(self):
        urls = self.params["urls"]
        count = self.params["count"]
        output_format = self.params.get("output_format", "json")
        min_comments = self.params.get("min_comments", 0)
        total_pages = len(urls)
        all_count = 0

        for pnum, url in enumerate(urls, 1):
            if self._stop:
                break
            self.log(f"\n[Trang {pnum}/{total_pages}] {url}")
            page_id = extract_user_id_from_url(url)
            if not page_id:
                self.log("  ✗ Không lấy được Page ID")
                continue
            self.log(f"  Page ID: {page_id}")
            try:
                post_scraper.USER_ID = page_id
                post_scraper.BASE_HEADERS["referer"] = (
                    f"https://www.facebook.com/profile.php?id={page_id}"
                )

                def process_batch(batch_posts, total_so_far, total_limit):
                    self.log(f"  Đang xử lý batch {len(batch_posts)} bài ({total_so_far}/{total_limit})…")
                    for j, post in enumerate(batch_posts, 1):
                        if self._stop:
                            return
                        post_id = post.get("post_id")
                        if not post_id:
                            continue
                        self.log(f"    [{j}] Post {post_id}…")
                        try:
                            comments, _ = fetch_comments_for_post(post_id)
                            save_post_data("page_post", post_id, post, comments, output_format)
                            self.log(f"      ✓ Đã lưu")
                            time.sleep(1)
                        except Exception as e:
                            self.log(f"      ✗ {e}")
                            save_post_data("page_post", post_id, post, [], output_format)

                self.log(f"  Đang tải {count} bài viết…")
                posts = fetch_page_posts(count, min_comments, batch_size=2,
                                         on_batch_complete=process_batch)
                self.log(f"  ✓ Hoàn thành: {len(posts)} bài")
                all_count += len(posts)
            except Exception as e:
                self.log(f"  ✗ Lỗi: {e}")

        self.finished_signal.emit(
            True, f"Hoàn thành: {all_count} bài từ {total_pages} trang"
        )

    # ── Group posts ──────────────────────────────────────────────────────────

    def scrape_group_posts(self):
        urls = self.params["urls"]
        count = self.params["count"]
        output_format = self.params.get("output_format", "json")
        min_comments = self.params.get("min_comments", 0)
        total_groups = len(urls)
        all_count = 0

        for gnum, url in enumerate(urls, 1):
            if self._stop:
                break
            self.log(f"\n[Nhóm {gnum}/{total_groups}] {url}")
            group_id = extract_group_id_from_url(url)
            if not group_id:
                self.log("  ✗ Không lấy được Group ID")
                continue
            self.log(f"  Group ID: {group_id}")
            try:
                group_post_scraper_v2.GROUP_ID = group_id
                group_post_scraper_v2.HEADERS["referer"] = (
                    f"https://www.facebook.com/groups/{group_id}/"
                )

                def process_batch(batch_posts, total_so_far, total_limit):
                    self.log(f"  Đang xử lý batch {len(batch_posts)} bài ({total_so_far}/{total_limit})…")
                    for j, post in enumerate(batch_posts, 1):
                        if self._stop:
                            return
                        post_id = post.get("post_id")
                        if not post_id:
                            continue
                        self.log(f"    [{j}] Post {post_id}…")
                        try:
                            comments, _ = fetch_comments_for_post(post_id)
                            save_post_data("group_post", post_id, post, comments, output_format)
                            self.log(f"      ✓ Đã lưu")
                            time.sleep(1)
                        except Exception as e:
                            self.log(f"      ✗ {e}")
                            save_post_data("group_post", post_id, post, [], output_format)

                self.log(f"  Đang tải {count} bài viết…")
                posts = fetch_group_posts(count, min_comments, batch_size=2,
                                          on_batch_complete=process_batch)
                self.log(f"  ✓ Hoàn thành: {len(posts)} bài")
                all_count += len(posts)
            except Exception as e:
                self.log(f"  ✗ Lỗi: {e}")

        self.finished_signal.emit(
            True, f"Hoàn thành: {all_count} bài từ {total_groups} nhóm"
        )

    # ── Website posts ────────────────────────────────────────────────────────

    def scrape_website_posts(self):
        from website_scrapper import WebCrawler
        from utils.output_handler import save_web_post

        urls = self.params["urls"]
        date_threshold: datetime = self.params["date_threshold"]
        output_format = self.params.get("output_format", "json")
        output_dir = self.params.get("output_dir", "web_post")
        total = len(urls)
        all_count = 0
        self.progress_signal.emit(0, total)

        for i, url in enumerate(urls, 1):
            if self._stop:
                break
            self.log(f"\n[{i}/{total}] Đang crawl: {url}")
            self.log(f"  Chỉ lấy bài từ ngày {date_threshold.strftime('%d/%m/%Y')} trở đi")
            try:
                crawler = WebCrawler(date_threshold=date_threshold)
                posts = crawler.crawl(url)
                self.log(f"  ✓ Tìm thấy {len(posts)} bài viết phù hợp")
                for post in posts:
                    if self._stop:
                        break
                    try:
                        path = save_web_post(post, output_dir, output_format)
                        title_short = (post.title or "")[:60]
                        date_str = post.date.strftime("%d/%m/%Y") if post.date else "?"
                        self.log(f"    ✓ [{date_str}] {title_short}")
                        self.log(f"       → {path}")
                        all_count += 1
                    except Exception as e:
                        self.log(f"    ✗ Lỗi lưu: {e}")
            except Exception as e:
                self.log(f"  ✗ Lỗi crawl {url}: {e}")
            self.progress_signal.emit(i, total)

        self.finished_signal.emit(
            True, f"Hoàn thành: đã lưu {all_count} bài viết từ {total} website"
        )


# ─── Main window ─────────────────────────────────────────────────────────────

class FacebookScraperUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.scraper_thread = None
        self._init_ui()

    # ── Build UI ─────────────────────────────────────────────────────────────

    def _init_ui(self):
        self.setWindowTitle("Facebook & Website Scraper")
        self.setMinimumSize(960, 740)
        self.resize(1000, 810)

        root = QWidget()
        self.setCentralWidget(root)
        outer = QVBoxLayout(root)
        outer.setContentsMargins(16, 12, 16, 12)
        outer.setSpacing(10)

        # ── Header ──────────────────────────────────────────────────────────
        header = QLabel("📘  Facebook & Website Scraper")
        header.setObjectName("headerTitle")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        outer.addWidget(header)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color: #dddfe2;")
        outer.addWidget(sep)

        # ── Tabs ─────────────────────────────────────────────────────────────
        self.tabs = QTabWidget()
        self.tabs.addTab(self._tab_simple_post(), "💬  Bài viết đơn")
        self.tabs.addTab(self._tab_page_posts(),  "📄  Trang (Page)")
        self.tabs.addTab(self._tab_group_posts(), "👥  Nhóm (Group)")
        self.tabs.addTab(self._tab_website(),     "🌐  Website")
        outer.addWidget(self.tabs)

        # ── Progress ─────────────────────────────────────────────────────────
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setFixedHeight(10)
        outer.addWidget(self.progress_bar)

        # ── Status label ─────────────────────────────────────────────────────
        self.status_label = QLabel("Sẵn sàng")
        self.status_label.setObjectName("statusLabel")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        outer.addWidget(self.status_label)

        # ── Log area ─────────────────────────────────────────────────────────
        log_group = QGroupBox("📋  Nhật ký hoạt động")
        log_layout = QVBoxLayout(log_group)
        log_layout.setSpacing(6)

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMinimumHeight(160)
        self.log_text.setMaximumHeight(240)
        self.log_text.setStyleSheet(
            "QTextEdit { background: #1b1e23; color: #e0e0e0; "
            "font-family: 'Consolas', 'Courier New', monospace; font-size: 12px; "
            "border-radius: 6px; padding: 6px; }"
        )
        log_layout.addWidget(self.log_text)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)

        clear_btn = QPushButton("🗑  Xoá log")
        clear_btn.setStyleSheet(BTN_CLEAR)
        clear_btn.setFixedWidth(120)
        clear_btn.clicked.connect(self.log_text.clear)
        btn_row.addWidget(clear_btn)

        self.stop_btn = QPushButton("⏹  Dừng lại")
        self.stop_btn.setObjectName("stopBtn")
        self.stop_btn.setFixedWidth(120)
        self.stop_btn.setEnabled(False)
        self.stop_btn.clicked.connect(self._stop_scraping)
        btn_row.addWidget(self.stop_btn)

        btn_row.addStretch()
        log_layout.addLayout(btn_row)
        outer.addWidget(log_group)

    # ── Tab builders ─────────────────────────────────────────────────────────

    def _fmt_combo(self) -> QComboBox:
        """Trả về ComboBox chọn định dạng output."""
        combo = QComboBox()
        combo.addItems([
            "JSON (.json)    — dữ liệu có cấu trúc",
            "Markdown (.md)  — văn bản có định dạng",
            "CSV (.csv)      — bảng tính",
            "Parquet (.parquet) — dữ liệu cột hiệu suất cao",
        ])
        combo.setToolTip(
            "JSON: phù hợp để xử lý tiếp với Python/API\n"
            "Markdown: đọc được trực tiếp, hỗ trợ tiêu đề/link\n"
            "CSV: mở bằng Excel hoặc Google Sheets\n"
            "Parquet: hiệu suất cao cho dữ liệu lớn (pandas)"
        )
        return combo

    def _tab_simple_post(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(10)

        # URL input
        url_grp = QGroupBox("🔗  URL bài viết Facebook")
        url_lay = QVBoxLayout(url_grp)
        url_lay.addWidget(QLabel(
            "Nhập một hoặc nhiều URL bài viết (mỗi URL một dòng):"
        ))
        self.simple_urls = QTextEdit()
        self.simple_urls.setPlaceholderText(
            "https://www.facebook.com/share/p/...\n"
            "https://www.facebook.com/permalink.php?story_fbid=..."
        )
        self.simple_urls.setFixedHeight(90)
        url_lay.addWidget(self.simple_urls)
        layout.addWidget(url_grp)

        # Output
        fmt_grp = QGroupBox("💾  Định dạng lưu file")
        fmt_lay = QHBoxLayout(fmt_grp)
        fmt_lay.addWidget(QLabel("Định dạng:"))
        self.simple_fmt = self._fmt_combo()
        fmt_lay.addWidget(self.simple_fmt)
        fmt_lay.addStretch()
        layout.addWidget(fmt_grp)

        btn = QPushButton("▶  Bắt đầu crawl bình luận")
        btn.setStyleSheet(BTN_GREEN)
        btn.clicked.connect(self._run_simple_post)
        layout.addWidget(btn)
        layout.addStretch()
        return tab

    def _tab_page_posts(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(10)

        url_grp = QGroupBox("🔗  URL Trang Facebook (Page / Profile)")
        url_lay = QVBoxLayout(url_grp)
        url_lay.addWidget(QLabel(
            "Nhập một hoặc nhiều URL trang, mỗi dòng một URL:"
        ))
        self.page_urls = QTextEdit()
        self.page_urls.setPlaceholderText(
            "https://www.facebook.com/profile.php?id=123456789\n"
            "https://www.facebook.com/tenpage"
        )
        self.page_urls.setFixedHeight(80)
        url_lay.addWidget(self.page_urls)

        opt_row = QHBoxLayout()
        opt_row.addWidget(QLabel("Số bài cần lấy:"))
        self.page_count = QSpinBox()
        self.page_count.setRange(1, 100_000)
        self.page_count.setValue(5)
        self.page_count.setToolTip("Số bài viết tối đa từ mỗi trang")
        opt_row.addWidget(self.page_count)
        opt_row.addSpacing(30)
        opt_row.addWidget(QLabel("Bình luận tối thiểu:"))
        self.page_min_comments = QSpinBox()
        self.page_min_comments.setRange(0, 10_000)
        self.page_min_comments.setValue(0)
        self.page_min_comments.setToolTip("Chỉ lấy bài có tối thiểu X bình luận (0 = tất cả)")
        opt_row.addWidget(self.page_min_comments)
        opt_row.addStretch()
        url_lay.addLayout(opt_row)
        layout.addWidget(url_grp)

        fmt_grp = QGroupBox("💾  Định dạng lưu file")
        fmt_lay = QHBoxLayout(fmt_grp)
        fmt_lay.addWidget(QLabel("Định dạng:"))
        self.page_fmt = self._fmt_combo()
        fmt_lay.addWidget(self.page_fmt)
        fmt_lay.addStretch()
        layout.addWidget(fmt_grp)

        btn = QPushButton("▶  Bắt đầu crawl bài trang")
        btn.setStyleSheet(BTN_BLUE)
        btn.clicked.connect(self._run_page_posts)
        layout.addWidget(btn)
        layout.addStretch()
        return tab

    def _tab_group_posts(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(10)

        url_grp = QGroupBox("🔗  URL Nhóm Facebook (Group)")
        url_lay = QVBoxLayout(url_grp)
        url_lay.addWidget(QLabel(
            "Nhập một hoặc nhiều URL nhóm, mỗi dòng một URL:"
        ))
        self.group_urls = QTextEdit()
        self.group_urls.setPlaceholderText(
            "https://www.facebook.com/groups/668881464321714/\n"
            "https://web.facebook.com/groups/tengroup"
        )
        self.group_urls.setFixedHeight(80)
        url_lay.addWidget(self.group_urls)

        opt_row = QHBoxLayout()
        opt_row.addWidget(QLabel("Số bài cần lấy:"))
        self.group_count = QSpinBox()
        self.group_count.setRange(1, 10_000)
        self.group_count.setValue(5)
        self.group_count.setToolTip("Số bài viết tối đa từ mỗi nhóm")
        opt_row.addWidget(self.group_count)
        opt_row.addSpacing(30)
        opt_row.addWidget(QLabel("Bình luận tối thiểu:"))
        self.group_min_comments = QSpinBox()
        self.group_min_comments.setRange(0, 10_000)
        self.group_min_comments.setValue(0)
        self.group_min_comments.setToolTip("Chỉ lấy bài có tối thiểu X bình luận (0 = tất cả)")
        opt_row.addWidget(self.group_min_comments)
        opt_row.addStretch()
        url_lay.addLayout(opt_row)
        layout.addWidget(url_grp)

        fmt_grp = QGroupBox("💾  Định dạng lưu file")
        fmt_lay = QHBoxLayout(fmt_grp)
        fmt_lay.addWidget(QLabel("Định dạng:"))
        self.group_fmt = self._fmt_combo()
        fmt_lay.addWidget(self.group_fmt)
        fmt_lay.addStretch()
        layout.addWidget(fmt_grp)

        btn = QPushButton("▶  Bắt đầu crawl bài nhóm")
        btn.setStyleSheet(BTN_ORANGE)
        btn.clicked.connect(self._run_group_posts)
        layout.addWidget(btn)
        layout.addStretch()
        return tab

    def _tab_website(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(10)

        # ── URL input ────────────────────────────────────────────────────────
        url_grp = QGroupBox("🔗  URL Website cần crawl")
        url_lay = QVBoxLayout(url_grp)
        url_lay.addWidget(QLabel(
            "Nhập một hoặc nhiều URL trang chủ / trang danh sách bài viết (mỗi dòng một URL):"
        ))
        self.web_urls = QTextEdit()
        self.web_urls.setPlaceholderText(
            "https://ptit.edu.vn/tin-tuc/\n"
            "https://example.com/news/\n"
            "https://example.com/blog/"
        )
        self.web_urls.setFixedHeight(90)
        url_lay.addWidget(self.web_urls)
        layout.addWidget(url_grp)

        # ── Date filter ──────────────────────────────────────────────────────
        date_grp = QGroupBox("📅  Bộ lọc ngày đăng  (chỉ có ở chế độ Website)")
        date_lay = QVBoxLayout(date_grp)

        self.web_use_date = QCheckBox(
            "Bật lọc ngày — chỉ lấy bài viết đăng từ ngày chỉ định trở đi"
        )
        self.web_use_date.setChecked(True)
        date_lay.addWidget(self.web_use_date)

        date_row = QHBoxLayout()
        lbl_from = QLabel("Từ ngày:")
        lbl_from.setFixedWidth(70)
        date_row.addWidget(lbl_from)

        self.web_date = QDateEdit()
        self.web_date.setCalendarPopup(True)
        self.web_date.setDate(QDate.currentDate().addDays(-30))
        self.web_date.setDisplayFormat("dd/MM/yyyy")
        self.web_date.setToolTip("Bài viết có ngày đăng trước mốc này sẽ bị bỏ qua")
        self.web_date.setFixedWidth(140)
        date_row.addWidget(self.web_date)

        hint_date = QLabel("← bài cũ hơn ngày này sẽ bị bỏ qua")
        hint_date.setStyleSheet("color: #8a8d91; font-size: 12px;")
        date_row.addWidget(hint_date)
        date_row.addStretch()
        date_lay.addLayout(date_row)

        # Kích hoạt/tắt date picker theo checkbox
        self.web_date.setEnabled(self.web_use_date.isChecked())
        self.web_use_date.toggled.connect(self.web_date.setEnabled)
        layout.addWidget(date_grp)

        # ── Output ───────────────────────────────────────────────────────────
        fmt_grp = QGroupBox("💾  Định dạng & thư mục lưu")
        fmt_lay = QVBoxLayout(fmt_grp)

        row1 = QHBoxLayout()
        row1.addWidget(QLabel("Định dạng:"))
        self.web_fmt = self._fmt_combo()
        row1.addWidget(self.web_fmt)
        row1.addStretch()
        fmt_lay.addLayout(row1)

        row2 = QHBoxLayout()
        row2.addWidget(QLabel("Thư mục lưu:"))
        self.web_output_dir = QLineEdit("web_post")
        self.web_output_dir.setFixedWidth(200)
        self.web_output_dir.setToolTip(
            "Thư mục gốc chứa kết quả.\n"
            "Cấu trúc: <thư mục>/<tên site>/<slug bài viết>.<ext>"
        )
        row2.addWidget(self.web_output_dir)
        row2.addStretch()
        fmt_lay.addLayout(row2)
        layout.addWidget(fmt_grp)

        # ── Action button ────────────────────────────────────────────────────
        btn = QPushButton("▶  Bắt đầu crawl website")
        btn.setStyleSheet(BTN_PURPLE)
        btn.clicked.connect(self._run_website)
        layout.addWidget(btn)
        layout.addStretch()
        return tab

    # ── Slot handlers ─────────────────────────────────────────────────────────

    @staticmethod
    def _fmt_str(combo: QComboBox) -> str:
        return ["json", "md", "csv", "parquet"][combo.currentIndex()]

    def _get_urls(self, text_edit: QTextEdit, label: str) -> list[str] | None:
        raw = text_edit.toPlainText().strip()
        if not raw:
            self._error(f"Vui lòng nhập {label}")
            return None
        urls = [u.strip() for u in raw.split("\n") if u.strip()]
        if not urls:
            self._error("Không tìm thấy URL hợp lệ")
            return None
        return urls

    def _run_simple_post(self):
        urls = self._get_urls(self.simple_urls, "URL bài viết")
        if not urls:
            return
        fmt = self._fmt_str(self.simple_fmt)
        self._log(f"Bắt đầu crawl {len(urls)} bài viết đơn — định dạng: {fmt}…")
        self._start("simple_post", {"urls": urls, "output_format": fmt})

    def _run_page_posts(self):
        urls = self._get_urls(self.page_urls, "URL trang Facebook")
        if not urls:
            return
        fmt = self._fmt_str(self.page_fmt)
        count = self.page_count.value()
        min_c = self.page_min_comments.value()
        extra = f" (tối thiểu {min_c} bình luận)" if min_c else ""
        self._log(f"Bắt đầu crawl {count} bài từ {len(urls)} trang{extra} — định dạng: {fmt}…")
        self._start("page_posts", {
            "urls": urls, "count": count,
            "min_comments": min_c, "output_format": fmt,
        })

    def _run_group_posts(self):
        urls = self._get_urls(self.group_urls, "URL nhóm Facebook")
        if not urls:
            return
        fmt = self._fmt_str(self.group_fmt)
        count = self.group_count.value()
        min_c = self.group_min_comments.value()
        extra = f" (tối thiểu {min_c} bình luận)" if min_c else ""
        self._log(f"Bắt đầu crawl {count} bài từ {len(urls)} nhóm{extra} — định dạng: {fmt}…")
        self._start("group_posts", {
            "urls": urls, "count": count,
            "min_comments": min_c, "output_format": fmt,
        })

    def _run_website(self):
        urls = self._get_urls(self.web_urls, "URL website")
        if not urls:
            return
        fmt = self._fmt_str(self.web_fmt)
        output_dir = self.web_output_dir.text().strip() or "web_post"

        if self.web_use_date.isChecked():
            qd = self.web_date.date()
            date_threshold = datetime(qd.year(), qd.month(), qd.day())
        else:
            date_threshold = datetime(2000, 1, 1)  # Không lọc

        self._log(
            f"Bắt đầu crawl {len(urls)} website — "
            f"từ ngày {date_threshold.strftime('%d/%m/%Y')} — định dạng: {fmt}…"
        )
        self._start("website", {
            "urls": urls,
            "date_threshold": date_threshold,
            "output_format": fmt,
            "output_dir": output_dir,
        })

    # ── Thread management ─────────────────────────────────────────────────────

    def _start(self, scraper_type: str, params: dict):
        if self.scraper_thread and self.scraper_thread.isRunning():
            self._error("Đang có tác vụ chạy. Vui lòng đợi hoặc nhấn ⏹ Dừng lại.")
            return
        self.scraper_thread = ScraperThread(scraper_type, params)
        self.scraper_thread.log_signal.connect(self._log)
        self.scraper_thread.progress_signal.connect(self._update_progress)
        self.scraper_thread.finished_signal.connect(self._on_finished)

        self.tabs.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.status_label.setText("⏳  Đang chạy…")

        self.scraper_thread.start()

    def _stop_scraping(self):
        if self.scraper_thread and self.scraper_thread.isRunning():
            self.scraper_thread.stop()
            self._log("⏹  Đang dừng… (chờ tác vụ hiện tại hoàn thành)")
            self.stop_btn.setEnabled(False)
            self.status_label.setText("⏹  Đang dừng…")

    def _on_finished(self, success: bool, message: str):
        self.tabs.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.progress_bar.setVisible(False)
        if success:
            self._log(f"✅  {message}")
            self.status_label.setText(f"✅  {message}")
            QMessageBox.information(self, "Hoàn thành", message)
        else:
            self._log(f"❌  {message}")
            self.status_label.setText(f"❌  {message}")
            self._error(message)

    def _update_progress(self, current: int, total: int):
        if total > 0:
            self.progress_bar.setValue(int(current / total * 100))

    def _log(self, msg: str):
        self.log_text.append(msg)
        cursor = self.log_text.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        self.log_text.setTextCursor(cursor)

    def _error(self, msg: str):
        QMessageBox.critical(self, "Lỗi", msg)
        self._log(f"❌  {msg}")


# ─── Entry point ─────────────────────────────────────────────────────────────

def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(APP_STYLESHEET)
    window = FacebookScraperUI()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
