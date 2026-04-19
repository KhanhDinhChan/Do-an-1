"""
Configuration file for Auto Video Editor
"""
import os

# Auto-setup FFmpeg from imageio-ffmpeg if system FFmpeg not found
try:
    import imageio_ffmpeg
    os.environ["IMAGEIO_FFMPEG_EXE"] = imageio_ffmpeg.get_ffmpeg_exe()
    print(f"Using FFmpeg from imageio-ffmpeg: {imageio_ffmpeg.get_ffmpeg_exe()}")
except ImportError:
    pass  # Will use system FFmpeg if available

# Base paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
FONTS_DIR = os.path.join(ASSETS_DIR, "fonts")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
TEMP_DIR = os.path.join(BASE_DIR, "temp")

# Persistent list of used image URLs (to avoid duplicates across runs)
USED_IMAGE_URLS_PATH = os.path.join(OUTPUT_DIR, "used_image_urls.txt")

# Template files
TITLE_TEMPLATE = os.path.join(os.path.dirname(BASE_DIR), "Form tiêu đề trống.png")

# Outro Video
OUTRO_VIDEO_PATH = os.path.join(os.path.dirname(BASE_DIR), "Final.mp4")

# Background music
BG_MUSIC_PATH = os.path.join(os.path.dirname(BASE_DIR), "Nothing Stopping Me Remix (Silver Smoke Remix) 1 hour (trích đoạn giữa).mp3")
BG_MUSIC_VOLUME = 0.08  # 8% âm lượng gốc - đủ nghe nhưng không át voice

# API Keys (set these in environment variables or here)
GEMINI_API_KEY = "AIzaSyCRwgA5uv2CMF-hGdc-0i2FXvAM4gOmNko"  # Get from https://makersuite.google.com/app/apikey
NEWSAPI_KEY = os.getenv("NEWSAPI_KEY", "")  # Optional - for NewsAPI.org

# Google Custom Search Engine API (for image search)
# Get API Key: https://console.cloud.google.com/apis/credentials
# Create Search Engine ID: https://programmablesearchengine.google.com/controlpanel/all
GOOGLE_CUSTOM_SEARCH_ENGINE_ID = "f6e10e362201244f3"  # YOUR SEARCH ENGINE ID HERE
GOOGLE_CSE_API_KEY = "AIzaSyALA8NpyCuJDcxN6F4t0X29XS-vXQ8eXRY"  # API key riêng cho Custom Search (không bị restrict)

# Google OAuth 2.0 Configuration
# Client secrets file should be in src/
GOOGLE_CLIENT_SECRETS_FILE = os.path.join(BASE_DIR, "client_secret_787376854550-82n88bprpnvk553ph06591vkqm5spu7u.apps.googleusercontent.com.json")
GOOGLE_TOKEN_FILE = os.path.join(BASE_DIR, "google_token.json")
GOOGLE_SHEET_ID = "1crqVPFCPmfypUJ9M3L7lkc49JhUHIoJDwLzXJYKJJUA"
GOOGLE_OAUTH_SCOPES = ["https://www.googleapis.com/auth/cloud-platform", "https://www.googleapis.com/auth/spreadsheets"]

# VBee API Configuration (Vietnamese TTS)
# Get API Key and App ID from https://api.vbee.vn/ -> "Danh sách Ứng dụng"
VBEE_API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NjcwNTgzOTd9.ivNITvBAwdQjkjYzK8M5SvLk--CcwHuy19jeRaNwpGI"  # Get from https://vbee.vn
VBEE_APP_ID = "b40e7d28-f990-4b9d-843c-a510e8ba07c6"  # Application ID
VBEE_API_URL = "https://vbee.vn/api/v1/tts"  # VBee TTS endpoint
VBEE_VOICE_CODE = "hn_female_ngochuyen_full_48k-fhg"  # Default Vietnamese voice

# Video settings
VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
VIDEO_FPS = 30
VIDEO_CODEC = "libx264"
VIDEO_AUDIO_CODEC = "aac"
VIDEO_BITRATE = "5000k"

# Font settings
TITLE_FONT = "Montserrat-Bold.ttf"  # Should be in assets/fonts/
TITLE_FONT_SIZE = 72  # Will be scaled to fit
SUBTITLE_FONT = "Montserrat-Bold.ttf"
SUBTITLE_FONT_SIZE = 48
SUBTITLE_BG_COLOR = (255, 255, 255)  # White
SUBTITLE_TEXT_COLOR = (0, 128, 0, 255)  # Green
SUBTITLE_PADDING = 20



# Animation settings
ANIMATION_TYPES = ["zoom_in", "zoom_out", "pan_left", "pan_right"]
ZOOM_SCALE = 1.15  # Zoom to 115%
PAN_DISTANCE = 0.1  # 10% of width/height

# Title/Intro settings
TITLE_DURATION = 4.0  # seconds
FADE_DURATION = 0.5  # seconds

# News settings - Focus on Dân Trí and VNExpress
NEWS_CATEGORIES = ["giáo dục", "education", "học sinh", "sinh viên", "đại học", "trường học"]
NEWS_SOURCES = [
    "https://dantri.com.vn/rss/giao-duc.rss",  # Dân Trí - Priority
    "https://vnexpress.net/rss/giao-duc.rss",  # VNExpress - Priority
    "https://giaoducthoidai.vn/rss/giao-duc-17.rss"  # Tuổi Trẻ - Backup
]
TARGET_SCRIPT_LENGTH = 150  # Target word count for script (about 1-2 minutes)
TARGET_SCRIPT_SENTENCES = (10, 15)  # Min 10, max 15 sentences
SCRIPT_DURATION_TARGET = (60, 90)  # 60-90 seconds (1-1.5 minutes)

# Image search settings (using Google Custom Search Engine API)
IMAGE_SEARCH_USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
IMAGE_MIN_WIDTH = 0  # Minimum image width for quality (HD)
IMAGE_MIN_HEIGHT = 0  # Minimum image height for quality (HD)

# 3-Layer Video Composition Settings
# Layer 1: Blurred background
BACKGROUND_BLUR_RADIUS = 25  # Gaussian blur radius for background
BACKGROUND_ZOOM_SCALE = 1.2  # Scale factor to fill frame (120%)

# Layer 2: Main image
MAIN_IMAGE_SCALE = 1.0  # Scale main image to 100% of width (to fit 1080px)
MAIN_IMAGE_POSITION = "center"  # Position: center, left, right

# Layer 3: Subtitle
SUBTITLE_TEXT_COLOR_RGB = (255, 255, 255)  # White text
SUBTITLE_OUTLINE_COLOR_RGB = (0, 0, 0)  # Black outline
SUBTITLE_OUTLINE_WIDTH = 4  # Outline thickness in pixels
SUBTITLE_POSITION_BOTTOM_OFFSET = 200  # Distance from bottom (higher for TikTok/Shorts UI area)

# Ensure directories exist
for directory in [ASSETS_DIR, FONTS_DIR, OUTPUT_DIR, TEMP_DIR]:
    os.makedirs(directory, exist_ok=True)
