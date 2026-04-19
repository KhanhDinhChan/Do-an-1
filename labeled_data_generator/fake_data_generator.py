"""
fake_data_generator.py - Tạo dữ liệu giả bằng Google Gemini AI.
Gồm: bài viết giả, hình ảnh giả, metadata giả.
"""
import os
import sys
import time
import json
import random
import hashlib
from datetime import datetime, timedelta

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
from models_config import DEFAULT_TEXT_MODEL, DEFAULT_IMAGE_MODEL
from google import genai
from google.genai import types

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGES_DIR = os.path.join(BASE_DIR, "images")
os.makedirs(IMAGES_DIR, exist_ok=True)

client = genai.Client(api_key=config.GEMINI_API_KEY)

# ============================================================
# FAKE TEXT GENERATION
# ============================================================

def generate_fake_post(use_ai=True):
    """Generate a fake news post about US-Iran conflict."""
    
    if not use_ai:
        # Fallback templates
        templates = [
            {
                "title": "Breaking: US Military Operations in Middle East Escalate",
                "content": "Recent military movements suggest heightened tensions. Intelligence sources report unusual activity at strategic military bases."
            },
            {
                "title": "Iran Announces New Defense Capabilities",
                "content": "Iranian military officials unveiled new defense systems today. The announcement comes amid heightened regional tensions."
            },
            {
                "title": "Regional Analysts Warn of Escalation Risks",
                "content": "International experts express concern about the current geopolitical situation. Multiple factors could trigger larger conflicts."
            },
        ]
        return random.choice(templates)
    
    try:
        prompt = """Generate a fake news article headline and content about US-Iran military tensions or conflict. 
        Make it seem realistic and plausible but completely fictional. 
        Include specific but false details (dates, locations, statistics).
        Format as JSON: {"title": "...", "content": "..."}"""
        
        response = client.models.generate_content(
            model=DEFAULT_TEXT_MODEL,
            contents=prompt,
        )
        
        # Parse JSON from response
        try:
            text = response.text.strip()
            # Try to extract JSON
            start = text.find("{")
            end = text.rfind("}") + 1
            if start >= 0 and end > start:
                json_str = text[start:end]
                result = json.loads(json_str)
                return result
        except:
            pass
        
        # Fallback if JSON parsing fails
        return {
            "title": response.text[:100],
            "content": response.text[100:300]
        }
    
    except Exception as e:
        print(f"  ✗ AI generation failed: {e}")
        return {
            "title": "Fake news article about US-Iran tensions",
            "content": "This is a placeholder fake article generated due to API limitations."
        }


def generate_fake_metadata():
    """Generate realistic but fake metadata."""
    
    platforms = ["Facebook", "Reddit", "Twitter", "News Site"]
    authors = [
        f"User_{random.randint(1000, 99999)}",
        f"NewsBot_{random.randint(100, 999)}",
        f"Journalist_{random.randint(100, 999)}",
        f"Analyst_{random.randint(100, 999)}",
    ]
    
    subreddits = ["worldnews", "politics", "geopolitics", "news", "military", "iran", "usa"]
    
    return {
        "author": random.choice(authors),
        "likes": str(random.randint(100, 50000)),
        "comments": str(random.randint(10, 1000)),
        "shares": str(random.randint(5, 500)),
        "subreddit": random.choice(subreddits),
        "date": (datetime.now() - timedelta(days=random.randint(1, 90))).isoformat(),
    }


# ============================================================
# FAKE IMAGE GENERATION
# ============================================================

def generate_image_with_imagen(prompt, filename):
    """Generate image using Gemini Imagen."""
    filepath = os.path.join(IMAGES_DIR, filename)
    try:
        response = client.models.generate_images(
            model=DEFAULT_IMAGE_MODEL,
            prompt=prompt,
            config=types.GenerateImagesConfig(
                number_of_images=1,
                output_mime_type="image/jpeg",
            ),
        )
        if response.generated_images and len(response.generated_images) > 0:
            response.generated_images[0].image.save(filepath)
            print(f"    ✓ Imagen image: {filename}")
            return os.path.abspath(filepath)
    except Exception as e:
        pass
    return ""


def generate_image_placeholder(prompt, index):
    """Generate a placeholder image with PIL."""
    filename = f"fake_placeholder_{index:04d}.jpg"
    filepath = os.path.join(IMAGES_DIR, filename)
    
    try:
        from PIL import Image, ImageDraw, ImageFont
        
        width, height = 800, 450
        img = Image.new("RGB", (width, height))
        draw = ImageDraw.Draw(img)
        
        # Random news theme colors
        colors = [
            ((20, 40, 80), (50, 100, 180)),
            ((100, 20, 20), (180, 50, 50)),
            ((20, 80, 20), (50, 150, 50)),
        ]
        c1, c2 = random.choice(colors)
        
        # Gradient background
        for y in range(height):
            r = int(c1[0] + (c2[0] - c1[0]) * y / height)
            g = int(c1[1] + (c2[1] - c1[1]) * y / height)
            b = int(c1[2] + (c2[2] - c1[2]) * y / height)
            draw.line([(0, y), (width, y)], fill=(r, g, b))
        
        # Add text
        try:
            font = ImageFont.truetype("arial.ttf", 18)
        except:
            font = ImageFont.load_default()
        
        # Truncate and wrap text
        text = prompt[:80]
        words = text.split()
        lines = []
        current = ""
        for word in words:
            if len(current) + len(word) < 40:
                current = (current + " " + word).strip()
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        
        # Draw text
        y_start = height // 2 - len(lines) * 20
        for line in lines:
            draw.text((20, y_start), line, fill=(255, 255, 255), font=font)
            y_start += 30
        
        # Watermark
        draw.text((width-250, height-30), "[AI GENERATED - FAKE]", fill=(255, 100, 100), font=font)
        
        img.save(filepath, "JPEG", quality=85)
        print(f"    ✓ Placeholder image: {filename}")
        return os.path.abspath(filepath)
    
    except Exception as e:
        print(f"    ✗ PIL image failed: {e}")
        # Create minimal JPEG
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
        with open(filepath, "wb") as f:
            f.write(minimal_jpeg)
        return os.path.abspath(filepath)


def generate_image(prompt, index, use_imagen=True):
    """Generate fake image - try Imagen first, then fallback to placeholder."""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    filename = f"fake_{timestamp}_{index:04d}.jpg"
    
    if use_imagen:
        result = generate_image_with_imagen(prompt, filename)
        if result:
            return result
    
    # Fallback to placeholder
    return generate_image_placeholder(prompt, index)


# ============================================================
# MAIN FAKE DATA GENERATION
# ============================================================

def generate_fake_data(count=50, use_imagen=False):
    """Generate fake posts with images and metadata."""
    
    results = []
    
    print("\n" + "="*60)
    print("FAKE DATA GENERATOR - Using Gemini AI")
    print("="*60)
    
    for i in range(count):
        print(f"\n  [{i+1}/{count}] Generating fake post...")
        
        # Generate fake post content
        post = generate_fake_post(use_ai=True)
        
        # Generate fake metadata
        metadata = generate_fake_metadata()
        
        # Generate fake image
        image_path = ""
        if post.get("content"):
            image_path = generate_image(post.get("content", "")[:100], i, use_imagen=use_imagen)
        
        result = {
            "id": f"fake_{i+1:04d}",
            "platform": random.choice(["Facebook", "Reddit", "Blog"]),
            "title": post.get("title", "Untitled"),
            "content": post.get("content", ""),
            "date": metadata["date"],
            "url": f"https://fakenews-{i+1:04d}.fake",
            "likes": metadata["likes"],
            "comments": metadata["comments"],
            "shares": metadata["shares"],
            "author": metadata["author"],
            "subreddit": metadata["subreddit"],
            "image_url": "",  # Fake doesn't have external URLs
            "local_image_path": image_path,
            "label": "fake",
        }
        results.append(result)
        
        # Avoid rate limiting
        if i % 5 == 0:
            time.sleep(1)
    
    print(f"\n  ✓ Generated {len(results)} fake posts")
    return results


if __name__ == "__main__":
    data = generate_fake_data(10, use_imagen=False)
    print(f"\nGenerated {len(data)} entries")
