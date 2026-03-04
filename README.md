<div align="center">

<img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
<img src="https://img.shields.io/badge/GUI-PyQt6-41CD52?style=for-the-badge&logo=qt&logoColor=white"/>
<img src="https://img.shields.io/badge/Scraping-Requests%20%2B%20BS4-red?style=for-the-badge&logo=python&logoColor=white"/>
<img src="https://img.shields.io/badge/Output-JSON%20%7C%20MD%20%7C%20CSV%20%7C%20Parquet-8B5CF6?style=for-the-badge"/>
<img src="https://img.shields.io/badge/License-Educational-lightgrey?style=for-the-badge"/>

# 📘 Facebook & Website Scraper

### Thu thập bài viết · bình luận · hình ảnh từ Facebook và Website — không Selenium, không browser

</div>

---

## 🤔 Công cụ này dùng để làm gì?

Bạn cần **thu thập dữ liệu văn bản từ Facebook hoặc website** để phục vụ nghiên cứu, phân tích dữ liệu, hoặc xây dựng dataset — nhưng không muốn mất công thao tác thủ công hay cấu hình Selenium phức tạp?

**Facebook & Website Scraper** giải quyết đúng bài toán đó:

- 🏫 Thu thập toàn bộ bài viết + bình luận từ **fanpage trường học / tổ chức**
- 👥 Lấy bài và thảo luận từ **nhóm cộng đồng Facebook** để phân tích xu hướng
- 📰 Crawl **tin tức / blog** từ bất kỳ website với bộ lọc ngày tự động
- 💬 Xuất dữ liệu sạch ra **JSON, Markdown, CSV, Parquet** — sẵn sàng đưa vào pipeline AI/ML

Tất cả thông qua giao diện **GUI trực quan** — không cần viết code.

---

## 🖼️ Giao diện thực tế

### Tab 📄 Trang (Fanpage)
![Tab Fanpage](docs/fanpage.png)

### Tab 👥 Nhóm (Group)
![Tab Group](docs/group.png)

### Tab 💬 Bài viết đơn (Post cá nhân)
![Tab Post cá nhân](docs/post_ca_nhan.png)

### Tab 🌐 Website (với bộ lọc ngày)
![Tab Website](docs/website.png)

---

## ✨ Tính năng

<div align="center">

| Chế độ | Dữ liệu thu thập | Bộ lọc ngày |
|:---:|---|:---:|
| 💬 **Bài viết đơn** | Văn bản · ảnh (album đầy đủ) · bình luận · reply | — |
| 📄 **Trang / Fanpage** | Hàng loạt bài viết · ảnh · bình luận theo trang | — |
| 👥 **Nhóm (Group)** | Bài viết · ảnh · bình luận từ nhóm công khai | — |
| 🌐 **Website** | Tiêu đề · nội dung · ngày đăng · ảnh từ website bất kỳ | ✅ |

</div>

**Định dạng xuất — áp dụng cho tất cả 4 chế độ:**

| | Định dạng | Dùng cho |
|:---:|---|---|
| 🟢 | **JSON** | Xử lý với Python, tích hợp REST API, pipeline AI |
| 🔵 | **Markdown** | Đọc trực tiếp, đưa vào wiki / Obsidian / Notion |
| 🟡 | **CSV** | Phân tích Excel, Google Sheets, Tableau |
| 🟣 | **Parquet** | Dữ liệu lớn với pandas, Spark, DuckDB |

**Tính năng nổi bật khác:**
- ⚡ Hỗ trợ nhập **nhiều URL cùng lúc** (mỗi dòng một URL)
- 🔄 **Retry tự động** với exponential backoff khi API lỗi tạm thời
- 🗃️ **Deduplication** — bỏ qua bài đã crawl khi tiếp tục phiên bị gián đoạn
- 🖼️ Lấy **toàn bộ ảnh album** (không giới hạn 5 ảnh đầu)
- ⏹️ Nút **Dừng giữa chừng** — huỷ task không cần tắt app
- 📋 **Dark console log** theo dõi tiến trình thời gian thực
- 🌐 Bộ nhận diện ngày **4 tầng** cho website (ISO, DD/MM, tiếng Việt, meta tags…)

---

## 🔄 Luồng hoạt động

### Kiến trúc tổng quan — 4 chế độ crawl

![Workflow Tổng Quan](docs/flow_main.png)

### Luồng chi tiết — Website crawler với bộ lọc ngày thông minh

![Workflow Website](docs/flow_web.png)

---

## 🚀 Cài đặt

### Yêu cầu

- **Python 3.10+**
- Session cookie/token Facebook hợp lệ (lấy từ trình duyệt — xem hướng dẫn bên dưới)
- Không cần Selenium, Playwright, hay bất kỳ thư viện browser automation nào

### 1 · Clone & cài thư viện

```bash
git clone https://github.com/<your-username>/facebook_post_comment_scraper
cd facebook_post_comment_scraper
pip install -r requirements.txt
```

> **Thư viện cần có** (`requirements.txt`):
> ```
> requests>=2.28.0        # HTTP requests
> PyQt6>=6.4.0            # Giao diện GUI
> python-dotenv>=1.0.0    # Đọc biến môi trường
> beautifulsoup4>=4.12.0  # Parse HTML website
> pandas>=2.0.0           # Xuất CSV / Parquet
> pyarrow>=14.0.0         # Hỗ trợ định dạng Parquet
> ```

### 2 · Cấu hình xác thực Facebook

Tạo file `.env` tại thư mục gốc của dự án:

```env
# ── Bắt buộc để crawl Facebook ──────────────────────────────────────
# Lấy từ DevTools (F12) → Network → chọn bất kỳ request đến facebook.com
# → Headers → "cookie" và "x-fb-lsd" hoặc tương đương.

FB_COOKIE=datr=xxx; sb=xxx; c_user=xxx; xs=xxx; ...
LSD=xxx

# ── Tuỳ chọn: Proxy ─────────────────────────────────────────────────
# PROXY=http://username:password@host:port
```

> **Lưu ý bảo mật**: Không commit file `.env` lên GitHub. File này đã được thêm vào `.gitignore`.

### 3 · Chạy ứng dụng

```bash
python facebook_ui.py
```

---

## 📖 Hướng dẫn sử dụng từng tab

<details>
<summary><b>💬 Tab Bài viết đơn</b> — crawl một hoặc nhiều bài Facebook cụ thể</summary>

**Dữ liệu thu thập:** Nội dung bài · toàn bộ ảnh album · bình luận cấp 1 · replies

**Các bước:**
1. Dán một hoặc nhiều URL bài viết Facebook *(mỗi dòng một URL)*
2. Chọn định dạng xuất
3. Nhấn **▶ Bắt đầu crawl bình luận**

**Cấu trúc output:**
```
simple_post/
└── <post_id>/
    └── <post_id>.json   ← hoặc .md / .csv / .parquet
```

**Ví dụ URL hợp lệ:**
```
https://www.facebook.com/share/p/AbCdEfGh/
https://www.facebook.com/permalink.php?story_fbid=123&id=456
https://www.facebook.com/photo?fbid=789
```
</details>

<details>
<summary><b>📄 Tab Trang (Fanpage / Profile)</b> — crawl hàng loạt bài từ trang</summary>

**Dữ liệu thu thập:** Danh sách bài viết · ảnh · bình luận từ Page hoặc Profile công khai

**Các bước:**
1. Dán URL trang / profile *(hỗ trợ nhiều URL cùng lúc)*
2. Điền **Số bài cần lấy** (ví dụ: `50`)
3. Điền **Bình luận tối thiểu** để lọc — `0` = lấy tất cả bài
4. Chọn định dạng và nhấn **▶ Bắt đầu crawl bài trang**

**Cấu trúc output:**
```
page_post/
└── <Tên trang>/
    └── <post_id>/
        └── <post_id>.md
```

**Ví dụ URL hợp lệ:**
```
https://www.facebook.com/HocvienPTIT
https://www.facebook.com/profile.php?id=100019577483175
```
</details>

<details>
<summary><b>👥 Tab Nhóm (Group)</b> — crawl bài viết từ nhóm Facebook</summary>

**Dữ liệu thu thập:** Các bài đăng trong nhóm · ảnh · bình luận + replies

**Các bước:**
1. Dán URL nhóm *(nhiều URL được — mỗi dòng một URL)*
2. Điền **Số bài** và **Bình luận tối thiểu**
3. Nhấn **▶ Bắt đầu crawl bài nhóm**

**Cấu trúc output:**
```
group_post/
└── <Tên nhóm>/
    └── <post_id>/
        └── <post_id>.csv
```

**Ví dụ URL hợp lệ:**
```
https://www.facebook.com/groups/668881464321714/
https://web.facebook.com/groups/tengroup/
```
</details>

<details>
<summary><b>🌐 Tab Website</b> — crawl bài từ website tin tức / blog với bộ lọc ngày ✨</summary>

Đây là tính năng độc đáo của công cụ: crawl **bất kỳ website** có trang danh sách bài viết, với khả năng **lọc theo ngày đăng** tự động.

**Dữ liệu thu thập:** Tiêu đề · nội dung đầy đủ · ngày đăng · ảnh đính kèm

**Các bước:**
1. Dán URL trang danh sách bài (trang chủ tin tức, trang `/blog/`, `/news/`…)
2. **Bật lọc ngày** → chọn mốc ngày bắt đầu từ date picker
   - ✅ Tick = chỉ lấy bài đăng từ ngày đó trở đi
   - ☐ Bỏ tick = lấy toàn bộ không phân biệt ngày
3. Chọn định dạng và thư mục lưu (mặc định `web_post/`)
4. Nhấn **▶ Bắt đầu crawl website**

**Cấu trúc output:**
```
web_post/
└── <tên-site>/
    └── <slug-bai-viet>/
        └── <slug>.json   ← hoặc .md / .csv / .parquet
```

**Bộ nhận diện ngày thông minh (4 tầng):**

| Tầng | Nguồn | Ví dụ |
|:---:|---|---|
| 1 | CSS attribute `datetime`, `content` (ISO) | `<time datetime="2025-03-01">` |
| 2 | Ngày standalone trong nội dung bài | `15/03/2025` một mình trên dòng |
| 3 | Text trong `.date`, `.post-date`, `.entry-date` | `15/03/2025` |
| 4 | Fallback — quét toàn bộ text trang | bất kỳ pattern ngày nào |

**Ví dụ URL:**
```
https://ptit.edu.vn/tin-tuc/
https://vnexpress.net/khoa-hoc/
https://yourblog.com/posts/
```
</details>

---

## � Demo output thực tế

> Dữ liệu bên dưới là kết quả **thực tế** được crawl từ fanpage **Học viện PTIT** — không chỉnh sửa.

### 🔵 Định dạng Markdown — fanpage PTIT

<details open>
<summary><b>📄 page_post/Học viện PTIT/1374161841420804/1374161841420804.md</b></summary>

```markdown
# Post 1374161841420804

**Source:** Học viện Công nghệ Bưu chính Viễn thông - PTIT

**URL:** https://www.facebook.com/HocvienPTIT/posts/pfbid0Si1TJEdLXmUu...

**Content:**

🎓 TỪ GIẢNG ĐƯỜNG ĐẾN THƯƠNG TRƯỜNG: HÀNH TRÌNH "THỰC CHIẾN" CỦA
CHÀNG SINH VIÊN QUẢN TRỊ KINH DOANH PTIT

"Vạn dặm đường bắt đầu từ một bước chân" – Đó là kim chỉ nam của
Nguyễn Xuân Diệu, cựu sinh viên Quản trị Kinh doanh PTIT, người đã
viết nên câu chuyện khởi nghiệp đầy ấn tượng ngay từ năm nhất đại học.

🌟 Hành trình không ngừng nghỉ:
- Năm 2021: Bắt đầu với vị trí CTV, nhanh chóng thăng tiến quản lý
  đội ngũ 6 nhân sự khi mới là tân sinh viên.
- Năm 2022: Bước ra khỏi vùng an toàn, thử sức với lĩnh vực Bất động
  sản đầy khốc liệt tại Hà Nội để rèn luyện bản lĩnh.
- Năm 2023: Chính thức thành lập doanh nghiệp riêng tại Bắc Ninh.

#PTIT #VinhDanhSinhVien #QuanTriKinhDoanh #KhoiNghiep #GenZ

**Images:**  ← 11 ảnh album được thu thập tự động
- https://scontent.fhan20-1.fna.fbcdn.net/v/t39.30808-6/640336076_...jpg
- https://scontent.fhan2-5.fna.fbcdn.net/v/t39.30808-6/641647846_...jpg
- https://scontent.fhan20-1.fna.fbcdn.net/v/t39.30808-6/643720689_...jpg
- ... (8 ảnh tiếp theo)

---
## Comments (25)

### 1. Chất
*Reactions: 2*

### 2. các bạn giỏi quá
*Reactions: 1*

### 3. Em đồng hương đỉnh quá
*Reactions: 1*
**Replies:**
  - Hoàng Văn Luật em cảm ơn anh Luật *(Reactions: 1)*

### 4. Nguyễn Xuân Diệu nhớ ngày bé tôi bế bạn suốt
*Reactions: 2*
**Replies:**
  - The Anh ok roommate nhớ *(Reactions: 1)*

### 5. Bạn này bá nhất AOV
*Reactions: 3*

### 6. Tự hào cháu tôi . Bạn đấy đúng là người tuổi trẻ tài cao đầy nỗ lực.
*Reactions: 2*
**Replies:**
  - Nguyễn Nụ cháu cảm ơn cô ạ *(Reactions: 1)*

### 7. Cảm ơn bạn Nguyễn Xuân Diệu vì thanh xuân rực rỡ...
*Reactions: 12*
**Replies:**
  - Do Van Phong đi ăn chay nhé *(Reactions: 0)*
  - Phan Mạnh Nguyên sấm chớp mãi phải mưa thôi *(Reactions: 2)*

### ... (18 bình luận tiếp theo)
```

</details>

### 🟢 Định dạng JSON — cấu trúc đầy đủ

<details>
<summary><b>📄 page_post/.../1374161841420804.json</b></summary>

```json
{
  "post_id": "1374161841420804",
  "source": "Học viện Công nghệ Bưu chính Viễn thông - PTIT",
  "post_date": "2025-03-01",
  "post_url": "https://www.facebook.com/HocvienPTIT/posts/pfbid0Si1TJEd...",
  "post_text": "🎓 TỪ GIẢNG ĐƯỜNG ĐẾN THƯƠNG TRƯỜNG: HÀNH TRÌNH THỰC CHIẾN...",
  "image_urls": [
    "https://scontent.fhan20-1.fna.fbcdn.net/v/t39.30808-6/640336076_...jpg",
    "https://scontent.fhan2-5.fna.fbcdn.net/v/t39.30808-6/641647846_...jpg",
    "https://scontent.fhan20-1.fna.fbcdn.net/v/t39.30808-6/643720689_...jpg"
  ],
  "video_urls": [],
  "comment_count": 25,
  "comments": [
    {
      "author": "Chất",
      "text": "Chất",
      "reactions": 2,
      "replies": []
    },
    {
      "author": "Nguyễn Xuân Diệu nhớ ngày bé tôi bế bạn suốt",
      "text": "Nguyễn Xuân Diệu nhớ ngày bé tôi bế bạn suốt",
      "reactions": 2,
      "replies": [
        {
          "author": "The Anh",
          "text": "ok roommate nhớ",
          "reactions": 1
        }
      ]
    },
    {
      "author": "Cảm ơn bạn Nguyễn Xuân Diệu...",
      "text": "Cảm ơn bạn Nguyễn Xuân Diệu vì thanh xuân rực rỡ...",
      "reactions": 12,
      "replies": [
        { "author": "Do Van Phong", "text": "đi ăn chay nhé", "reactions": 0 },
        { "author": "Phan Mạnh Nguyên", "text": "sấm chớp mãi phải mưa thôi", "reactions": 2 }
      ]
    }
  ]
}
```

</details>

### 🌐 Định dạng JSON — website crawler

<details>
<summary><b>📄 web_post/ptit-edu-vn/tin-tuc-abc/tin-tuc-abc.json</b></summary>

```json
{
  "source": "https://ptit.edu.vn/tin-tuc/",
  "post_type": "web",
  "title": "PTIT công bố điểm chuẩn năm học 2025–2026",
  "date": "2025-08-20",
  "url": "https://ptit.edu.vn/tin-tuc/ptit-cong-bo-diem-chuan-2025",
  "content": "Học viện Công nghệ Bưu chính Viễn thông vừa chính thức\ncông bố điểm trúng tuyển năm học 2025–2026. Theo đó, điểm chuẩn\ncác ngành dao động từ 18.0 đến 26.5 điểm...",
  "images": [
    "https://ptit.edu.vn/uploads/2025/08/diem-chuan-2025.jpg",
    "https://ptit.edu.vn/uploads/2025/08/bang-diem-chuan.jpg"
  ]
}
```

</details>

### 🟡 Định dạng CSV — xem trực tiếp trong Excel / Google Sheets

<details>
<summary><b>📄 page_post/.../1374161841420804.csv</b></summary>

```
post_id,source,post_date,post_url,post_text,image_urls,video_urls,comment_count
1374161841420804,Học viện PTIT,2025-03-01,https://facebook.com/...,"🎓 TỪ GIẢNG ĐƯỜNG...","https://scontent...jpg; https://scontent...jpg","",25
```

> Mỗi hàng là một bài viết. Ảnh và video được nối bằng `;`.

</details>

---

## 📁 Cấu trúc source code

```
facebook_post_comment_scraper/
│
├── 🚀 facebook_ui.py              ← Điểm vào chính — GUI 4 tab (PyQt6)
├── ⚙️  main.py                    ← CLI + hàm tiện ích dùng chung
│
├── 📄 post_scraper.py             ← Crawl Page / Profile Facebook
├── 👥 group_post_scraper_v2.py    ← Crawl Group Facebook
├── 💬 comment_scraper.py          ← Crawl bình luận và reply (GraphQL)
├── 🖼️  single_post_image.py       ← Trích xuất ảnh album từ bài đơn
├── 🌐 website_scrapper.py         ← Crawl website (HTTP + BeautifulSoup4)
│
├── utils/
│   ├── __init__.py
│   └── output_handler.py          ← Post dataclass + hàm lưu web post
│
├── docs/                          ← Ảnh demo cho README
├── .env                           ← Cookie & token (KHÔNG commit)
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 🛠️ Xử lý sự cố thường gặp

| Triệu chứng | Nguyên nhân | Giải pháp |
|---|---|---|
| `Failed after 5 attempts` | Cookie/token expired | Lấy lại cookie từ DevTools trình duyệt |
| Không có bài nào được trả về | URL sai / nội dung private | Kiểm tra URL, đảm bảo trang công khai |
| GUI không mở được | PyQt6 chưa cài đúng | `pip install --upgrade PyQt6` |
| Website không nhận diện được ngày | HTML dùng selector lạ | Thêm selector vào `DATE_SELECTORS_*` trong `website_scrapper.py` |
| Lỗi import parquet | Thiếu pyarrow | `pip install pyarrow` |
| Lỗi `ModuleNotFoundError: utils` | Chạy sai thư mục | `cd facebook_post_comment_scraper` rồi chạy lại |

### Bật debug log

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

---

## ⚠️ Lưu ý quan trọng

> **Điều khoản dịch vụ**: Công cụ này sử dụng Facebook's internal GraphQL API theo cách không chính thức và có thể vi phạm ToS của Facebook/Meta.
> **Chỉ sử dụng cho mục đích nghiên cứu và giáo dục. Người dùng tự chịu hoàn toàn trách nhiệm pháp lý.**

- 🐢 Thêm delay giữa các request để tránh bị rate limit / block IP
- 🔒 Không chia sẻ file `.env` chứa session token
- ⚖️ Tuân thủ Luật An ninh mạng, GDPR và các quy định bảo vệ dữ liệu cá nhân
- 🚫 Không crawl thông tin cá nhân trái phép

---

## 🗺️ Lộ trình phát triển

| Trạng thái | Tính năng |
|:---:|---|
| ✅ | Crawl Page, Group, bài đơn Facebook (GraphQL) |
| ✅ | Crawl Website với bộ lọc ngày 4 tầng |
| ✅ | Xuất 4 định dạng: JSON · Markdown · CSV · Parquet |
| ✅ | GUI hiện đại 4 tab, dark console log (PyQt6) |
| ✅ | Nút Dừng giữa chừng, thanh tiến trình |
| ✅ | Retry tự động, dedup bài, album ảnh đầy đủ |
| ✅ | Hỗ trợ nhiều URL cùng lúc |
| 🔜 | Export Excel (`.xlsx`) |
| 🔜 | Lọc bài theo từ khoá |
| 🔜 | Scheduler — crawl tự động theo lịch |
| 🔜 | Web interface (FastAPI + frontend) |

---

<div align="center">

**Được xây dựng bằng Python · PyQt6 · Requests · BeautifulSoup4**

*Không liên kết hay được chứng nhận bởi Facebook / Meta*

</div>
