"""
generator.py - Tạo dữ liệu tin giả bằng Gemini AI.
- Bài viết giả: Gemini text generation
- Hình ảnh giả: Gemini Imagen 3.0 (với fallback)
- Metadata giả: Tạo ngẫu nhiên
Tất cả hình ảnh được lưu cục bộ.
"""
import os
import sys
import csv
import json
import time
import random
import hashlib
from datetime import datetime, timedelta

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

from google import genai
from google.genai import types

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGES_DIR = os.path.join(BASE_DIR, "images")
os.makedirs(IMAGES_DIR, exist_ok=True)

# Gemini client
client = genai.Client(api_key=config.GEMINI_API_KEY)

# ============================================================
# IMAGE GENERATION
# ============================================================

def check_imagen_availability():
    """Check if Imagen model is available for this API key."""
    try:
        for model in client.models.list():
            if "imagen" in model.name.lower():
                print(f"  [OK] Imagen model found: {model.name}")
                return True
        print("  [WARN] Imagen model not found in the list.")
        return False
    except Exception as e:
        print(f"  [ERR] Error checking models: {e}")
        return False


def generate_image_gemini(prompt, filename):
    """Generate an image using Gemini Imagen 3.0 and save locally."""
    filepath = os.path.join(IMAGES_DIR, filename)
    try:
        response = client.models.generate_images(
            model="imagen-3.0-generate-002",
            prompt=prompt,
            config=types.GenerateImagesConfig(
                number_of_images=1,
                output_mime_type="image/jpeg",
            ),
        )
        if response.generated_images and len(response.generated_images) > 0:
            response.generated_images[0].image.save(filepath)
            print(f"  [IMG] Imagen generated: {filename}")
            return os.path.abspath(filepath)
        else:
            print(f"  [WARN] Imagen returned empty result for: {prompt[:50]}")
            return ""
    except Exception as e:
        print(f"  [ERR] Imagen failed: {e}")
        return ""


def generate_image_gemini_multimodal(prompt, filename):
    """
    Fallback: Use Gemini 2.0 Flash multimodal to generate an image.
    This model can output images inline.
    """
    filepath = os.path.join(IMAGES_DIR, filename)
    try:
        response = client.models.generate_content(
            model="gemini-2.0-flash-exp",
            contents=f"Generate a realistic news photo for this article: {prompt}",
            config=types.GenerateContentConfig(
                response_modalities=["IMAGE", "TEXT"],
            ),
        )
        # Check for image parts in response
        if response.candidates:
            for part in response.candidates[0].content.parts:
                if part.inline_data and part.inline_data.mime_type.startswith("image/"):
                    ext = ".jpg" if "jpeg" in part.inline_data.mime_type else ".png"
                    filepath = filepath.replace(".jpg", ext).replace(".png", ext)
                    with open(filepath, "wb") as f:
                        f.write(part.inline_data.data)
                    print(f"  [IMG] Multimodal generated: {filename}")
                    return os.path.abspath(filepath)
        print(f"  [WARN] Multimodal did not return image for: {prompt[:50]}")
        return ""
    except Exception as e:
        print(f"  [ERR] Multimodal image gen failed: {e}")
        return ""


def generate_image_placeholder(prompt, index, filepath=None):
    """
    Create a simple placeholder image using PIL if available,
    or generate a colored rectangle with text overlay.
    """
    filename = f"fake_placeholder_{index:04d}.jpg"
    if filepath:
        full_path = filepath
    else:
        full_path = os.path.join(IMAGES_DIR, filename)

    try:
        from PIL import Image, ImageDraw, ImageFont

        # Create a news-like image with gradient background
        width, height = 800, 450
        img = Image.new("RGB", (width, height))
        draw = ImageDraw.Draw(img)

        # Random news-like color scheme
        colors = [
            ((30, 50, 80), (60, 100, 150)),    # Dark blue
            ((80, 20, 20), (150, 50, 50)),      # Dark red
            ((20, 60, 20), (50, 120, 50)),      # Dark green
            ((60, 60, 20), (120, 120, 50)),     # Olive
        ]
        c1, c2 = random.choice(colors)

        for y in range(height):
            r = int(c1[0] + (c2[0] - c1[0]) * y / height)
            g = int(c1[1] + (c2[1] - c1[1]) * y / height)
            b = int(c1[2] + (c2[2] - c1[2]) * y / height)
            draw.line([(0, y), (width, y)], fill=(r, g, b))

        # Add text
        try:
            font = ImageFont.truetype("arial.ttf", 20)
        except Exception:
            font = ImageFont.load_default()

        text = prompt[:80] + "..." if len(prompt) > 80 else prompt
        # Word wrap
        words = text.split()
        lines = []
        current_line = ""
        for word in words:
            if len(current_line + " " + word) < 40:
                current_line = (current_line + " " + word).strip()
            else:
                lines.append(current_line)
                current_line = word
        lines.append(current_line)

        y_pos = height // 2 - len(lines) * 15
        for line in lines:
            draw.text((20, y_pos), line, fill=(255, 255, 255), font=font)
            y_pos += 30

        # Add "AI GENERATED" watermark
        draw.text((width - 200, height - 30), "[AI GENERATED - FAKE]", fill=(255, 100, 100), font=font)

        img.save(full_path, "JPEG", quality=85)
        print(f"  [IMG] Placeholder created: {filename}")
        return os.path.abspath(full_path)

    except ImportError:
        # Fallback: create a minimal JPEG manually
        print(f"  [WARN] PIL not available, creating minimal placeholder")
        # Create a minimal valid JPEG (1x1 pixel)
        minimal_jpeg = bytes([
            0xFF, 0xD8, 0xFF, 0xE0, 0x00, 0x10, 0x4A, 0x46, 0x49, 0x46, 0x00, 0x01,
            0x01, 0x00, 0x00, 0x01, 0x00, 0x01, 0x00, 0x00, 0xFF, 0xDB, 0x00, 0x43,
            0x00, 0x08, 0x06, 0x06, 0x07, 0x06, 0x05, 0x08, 0x07, 0x07, 0x07, 0x09,
            0x09, 0x08, 0x0A, 0x0C, 0x14, 0x0D, 0x0C, 0x0B, 0x0B, 0x0C, 0x19, 0x12,
            0x13, 0x0F, 0x14, 0x1D, 0x1A, 0x1F, 0x1E, 0x1D, 0x1A, 0x1C, 0x1C, 0x20,
            0x24, 0x2E, 0x27, 0x20, 0x22, 0x2C, 0x23, 0x1C, 0x1C, 0x28, 0x37, 0x29,
            0x2C, 0x30, 0x31, 0x34, 0x34, 0x34, 0x1F, 0x27, 0x39, 0x3D, 0x38, 0x32,
            0x3C, 0x2E, 0x33, 0x34, 0x32, 0xFF, 0xC0, 0x00, 0x0B, 0x08, 0x00, 0x01,
            0x00, 0x01, 0x01, 0x01, 0x11, 0x00, 0xFF, 0xC4, 0x00, 0x1F, 0x00, 0x00,
            0x01, 0x05, 0x01, 0x01, 0x01, 0x01, 0x01, 0x01, 0x00, 0x00, 0x00, 0x00,
            0x00, 0x00, 0x00, 0x00, 0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08,
            0x09, 0x0A, 0x0B, 0xFF, 0xC4, 0x00, 0xB5, 0x10, 0x00, 0x02, 0x01, 0x03,
            0xFF, 0xDA, 0x00, 0x08, 0x01, 0x01, 0x00, 0x00, 0x3F, 0x00, 0x7B, 0x40,
            0xFF, 0xD9
        ])
        with open(full_path, "wb") as f:
            f.write(minimal_jpeg)
        return os.path.abspath(full_path)


def generate_image(prompt, index, use_imagen=True):
    """
    Generate an image using the best available method.
    Priority: Imagen 3.0 -> Gemini Multimodal -> Placeholder
    """
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    filename = f"fake_{timestamp}_{index:04d}.jpg"

    if use_imagen:
        result = generate_image_gemini(prompt, filename)
        if result:
            return result

    # Fallback to multimodal
    result = generate_image_gemini_multimodal(prompt, filename)
    if result:
        return result

    # Final fallback: placeholder
    return generate_image_placeholder(prompt, index)


# ============================================================
# TEXT GENERATION (FAKE NEWS)
# ============================================================

FAKE_NEWS_PROMPT = """You are a dataset generator for AI training purposes ONLY.
Generate a FAKE news article about the US-Iran military conflict.
The article should be realistic-looking but contain fabricated information.
This is for training AI to detect fake news — NOT for spreading misinformation.

Requirements:
1. Write in English
2. Create a believable but FALSE headline
3. Write 3-5 paragraphs of fake content
4. Include specific but fabricated details (dates, names, locations, numbers)
5. Make the writing style match a {platform} post
6. Topic focus: {topic}

Output in this exact JSON format:
{{
    "title": "headline here",
    "content": "full article text here",
    "image_prompt": "a detailed description for generating a matching news photo",
    "topic_tags": ["tag1", "tag2", "tag3"]
}}

IMPORTANT: Output ONLY valid JSON, no markdown formatting, no code blocks.
"""

TOPICS = [
    "US military strike on Iranian nuclear facility",
    "Iran retaliatory missile attack on US military base",
    "US naval confrontation with Iranian vessels in Persian Gulf",
    "Iranian cyber attack on US infrastructure",
    "US sanctions impact on Iranian economy",
    "Secret US-Iran diplomatic negotiations",
    "Iranian drone attack on US allies",
    "US special forces operation in Iran",
    "Iran shooting down US surveillance drone",
    "US aircraft carrier deployment near Iran",
    "Iranian proxy attack on US embassy",
    "US intelligence leak about Iran war plans",
    "Iran nuclear deal collapse and military escalation",
    "US evacuation of citizens from Middle East",
    "Iranian retaliation targets US oil interests",
    "Peace talks between US and Iran break down",
    "US allies refuse to join Iran military coalition",
    "Iran threatens to close Strait of Hormuz",
    "US deploys THAAD missile system near Iran",
    "Iranian Revolutionary Guard captures US sailors",
]

PLATFORMS = ["Facebook", "Reddit"]


def generate_fake_article(index, topic=None, platform=None):
    """Generate a single fake news article using Gemini."""
    if not topic:
        topic = random.choice(TOPICS)
    if not platform:
        platform = random.choice(PLATFORMS)

    prompt = FAKE_NEWS_PROMPT.format(platform=platform, topic=topic)

    try:
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.9,
                max_output_tokens=2000,
            ),
        )

        text = response.text.strip()
        # Clean up response - remove markdown code blocks if present
        if text.startswith("```"):
            text = text.split("\n", 1)[1] if "\n" in text else text[3:]
        if text.endswith("```"):
            text = text[:-3]
        if text.startswith("json"):
            text = text[4:]
        text = text.strip()

        data = json.loads(text)
        return {
            "title": data.get("title", "Untitled"),
            "content": data.get("content", ""),
            "image_prompt": data.get("image_prompt", topic),
            "topic_tags": data.get("topic_tags", []),
            "platform": platform,
            "topic": topic,
        }

    except json.JSONDecodeError as e:
        print(f"  [WARN] JSON parse failed for article #{index}, using raw text")
        return {
            "title": f"Breaking: {topic}",
            "content": text if 'text' in dir() else f"Fake article about {topic}",
            "image_prompt": topic,
            "topic_tags": ["US", "Iran", "conflict"],
            "platform": platform,
            "topic": topic,
        }
    except Exception as e:
        print(f"  [ERR] Gemini API error for article #{index}: {e}")
        return None


def generate_fake_metadata(platform):
    """Generate realistic-looking fake metadata."""
    now = datetime.now()
    random_days = random.randint(0, 365)
    random_hours = random.randint(0, 23)
    fake_date = now - timedelta(days=random_days, hours=random_hours)

    if platform == "Reddit":
        return {
            "date": fake_date.isoformat(),
            "likes": str(random.randint(50, 50000)),
            "comments": str(random.randint(10, 5000)),
            "shares": "0",
            "subreddit": random.choice([
                "r/worldnews", "r/geopolitics", "r/news",
                "r/military", "r/iran", "r/politics",
                "r/MiddleEastNews", "r/InternationalNews"
            ]),
        }
    else:  # Facebook
        return {
            "date": fake_date.isoformat(),
            "likes": str(random.randint(100, 100000)),
            "comments": str(random.randint(20, 10000)),
            "shares": str(random.randint(10, 5000)),
            "subreddit": "",
        }


def generate_fake_data(count=50, use_imagen=True):
    """Generate multiple fake news articles with images."""
    print("\n" + "=" * 60)
    print("  FAKE DATA GENERATOR - US-Iran Conflict")
    print("=" * 60)

    # Check Imagen availability
    if use_imagen:
        print("\nChecking Imagen 3.0 availability...")
        imagen_available = check_imagen_availability()
        if not imagen_available:
            print("  Will use fallback image generation methods.")
            use_imagen = False

    results = []
    for i in range(count):
        print(f"\n--- Generating fake entry {i+1}/{count} ---")

        # Generate article
        article = generate_fake_article(i + 1)
        if not article:
            print(f"  [SKIP] Failed to generate article #{i+1}")
            continue

        # Generate metadata
        metadata = generate_fake_metadata(article["platform"])

        # Generate image
        print(f"  Generating image for: {article['image_prompt'][:50]}...")
        local_image_path = generate_image(article["image_prompt"], i + 1, use_imagen=use_imagen)

        result = {
            "id": f"fake_{i+1:04d}",
            "platform": article["platform"],
            "title": article["title"],
            "content": article["content"],
            "date": metadata["date"],
            "url": f"https://fake-news-dataset.local/article/{i+1}",
            "likes": metadata["likes"],
            "comments": metadata["comments"],
            "shares": metadata["shares"],
            "subreddit": metadata["subreddit"],
            "image_url": "",
            "local_image_path": local_image_path,
            "label": "fake",
        }
        results.append(result)
        print(f"  [OK] Fake #{len(results)}: {article['title'][:60]}...")

        # Rate limiting to avoid API quota
        time.sleep(random.uniform(1, 3))

    print(f"\n{'='*60}")
    print(f"  TOTAL FAKE DATA GENERATED: {len(results)}")
    print(f"{'='*60}")

    return results


def save_to_csv(data, filename="fake_data.csv"):
    """Save generated data to CSV."""
    filepath = os.path.join(BASE_DIR, filename)
    if not data:
        print("[WARN] No data to save")
        return filepath

    fieldnames = [
        "id", "platform", "title", "content", "date", "url",
        "likes", "comments", "shares", "subreddit",
        "image_url", "local_image_path", "label"
    ]

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in data:
            writer.writerow(row)

    print(f"\n[SAVED] Fake data saved to: {filepath}")
    return filepath


if __name__ == "__main__":
    data = generate_fake_data(count=50, use_imagen=True)
    save_to_csv(data)
