"""
config_template.py - Tham khảo cấu hình cho labeled_data_generator
Sao chép các thiết lập này vào config.py chính
"""

# =========================================================================
# GEMINI API KEY - LẤY TỪ https://makersuite.google.com/app/apikey
# =========================================================================
GEMINI_API_KEY = "AIzaSyXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX"  # ← Thay bằng key thật

# =========================================================================
# CÀI ĐẶT LABELED DATA GENERATOR
# =========================================================================

# Số lượng entries target
LABELED_DATA_CONFIG = {
    "total_entries": 100,      # Tổng số posts
    "real_posts": 50,          # Số real posts từ social media
    "fake_posts": 50,          # Số fake posts từ AI
    "use_imagen": False,       # Dùng Imagen 3.0 hay fallback PIL
}

# Tìm kiếm keywords cho scraper
SEARCH_KEYWORDS = [
    "US Iran war",
    "US Iran conflict",
    "Iran US military",
    "Iran attack US",
    "US strike Iran",
    "chiến tranh Mỹ Iran",
    "xung đột Mỹ Iran",
]

# Reddit settings
REDDIT_CONFIG = {
    "enabled": True,
    "max_posts": 30,
    "search_limit": 5,        # Số keywords tìm kiếm
    "timeout": 30000,         # Milliseconds
}

# Facebook settings
FACEBOOK_CONFIG = {
    "enabled": True,
    "max_posts": 30,
    "use_actual_scraping": False,  # Facebook rất khó scrape - dùng fallback data
}

# Image generation settings
IMAGE_CONFIG = {
    "use_imagen": False,              # Imagen 3.0 (cần access + quota)
    "use_placeholder": True,          # PIL placeholder (luôn hoạt động)
    "image_size": (800, 450),         # Kích thước placeholder
    "add_watermark": True,            # Thêm watermark "AI GENERATED - FAKE"
    "quality": 85,                    # JPEG quality (0-95)
}

# AI text generation settings
TEXT_CONFIG = {
    "model": "gemini-2.0-flash-exp",  # Model dùng cho text
    "temperature": 0.7,               # Creativity level (0-1)
    "max_output_tokens": 500,         # Max length
    "use_ai": True,                   # Dùng AI hay fallback template
}

# =========================================================================
# CÀI ĐẶT NÂNG CAO
# =========================================================================

# Playwright browser settings
PLAYWRIGHT_CONFIG = {
    "headless": True,                 # Chạy ẩn (không hiển thị browser)
    "viewport": (1920, 1080),
    "timeout": 30000,
}

# Request headers (tránh bị block)
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
]

# =========================================================================
# CÀI ĐẶT OUTPUT
# =========================================================================

OUTPUT_CONFIG = {
    "csv_filename": "labeled_dataset.csv",
    "shuffle_data": True,            # Xáo trộn real/fake
    "include_image_urls": True,      # Giữ nguyên external URLs
    "include_local_paths": True,     # Thêm path cục bộ
}

# CSV column order
CSV_COLUMNS = [
    "id",                # Mã định danh
    "label",             # real/fake
    "platform",          # Reddit/Facebook/Blog
    "author",            # Tác giả
    "title",             # Tiêu đề
    "content",           # Nội dung
    "date",              # Ngày đăng
    "url",               # Đường dẫn
    "likes",             # Số like
    "comments",          # Số comment
    "shares",            # Số share
    "subreddit",         # Subreddit (nếu từ Reddit)
    "image_url",         # URL ảnh gốc
    "local_image_path",  # Đường dẫn ảnh cục bộ
]

# =========================================================================
# CÀI ĐẶT LOGGING
# =========================================================================

LOGGING_CONFIG = {
    "verbose": True,              # In chi tiết
    "log_file": "labeled_data_generator.log",
    "log_level": "INFO",          # DEBUG / INFO / WARNING / ERROR
}

# =========================================================================
# ĐỀ XUẤT COMBINATIONS
# =========================================================================

"""
Dưới đây là các cách cấu hình phổ biến:

1. NHANH CHÓNG (2-3 phút):
   - use_imagen: False
   - real_posts: 20
   - fake_posts: 20
   - use_placeholder: True
   
2. CHUẨN (5-10 phút):
   - use_imagen: False
   - real_posts: 50
   - fake_posts: 50
   - use_placeholder: True
   
3. ĐẦY ĐỦ (15-30 phút):
   - use_imagen: True
   - real_posts: 100
   - fake_posts: 100
   - use_placeholder: False
   
4. CHỈ REAL DATA (không AI):
   - reddit_enabled: True
   - facebook_enabled: True
   - fake_posts: 0
   
5. CHỈ FAKE DATA (AI generation):
   - reddit_enabled: False
   - facebook_enabled: False
   - real_posts: 0
"""

# =========================================================================
# MẪU SỬ DỤNG
# =========================================================================

if __name__ == "__main__":
    print("Cài đặt cho Labeled Data Generator")
    print(f"API Key set: {bool(GEMINI_API_KEY)}")
    print(f"Config: {LABELED_DATA_CONFIG}")
