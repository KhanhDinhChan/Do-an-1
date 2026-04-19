"""
create_50_entries.py - Tạo nhanh 50 dữ liệu có gắn nhãn
Với local image paths cho tất cả - Sử dụng Gemini API
"""
import os
import sys
import csv
import random
import json
from datetime import datetime, timedelta

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
from google import genai

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
IMAGES_DIR = os.path.join(BASE_DIR, "images")
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(IMAGES_DIR, exist_ok=True)

client = genai.Client(api_key=config.GEMINI_API_KEY)

# ============================================================
# SAMPLE DATA TEMPLATES (để tạo nhanh mà không cần cào web)
# ============================================================

REAL_POSTS_TEMPLATES = [
    "US increases military presence in Middle East amid Iran tensions",
    "Iran responds to US military operations in the region",
    "Reports of escalated military activity between USA and Iran",
    "Intelligence agencies warn of rising tensions with Iran",
    "US Navy conducts operations in Persian Gulf",
    "Iran conducts military drills near US forces",
]

FAKE_TOPICS = [
    "US military attack on Iranian facilities",
    "Iran launches counterattack against US bases",
    "New weapons revealed by Iranian military",
    "US fighter jets shot down over Middle East",
    "Iran threatens US military bases",
    "US launches secret operation against Iran",
]

REAL_CONTENT_TEMPLATES = [
    "Military analysts report heightened tensions in the region with increased deployed forces.",
    "Recent developments suggest ongoing monitoring of the situation by international observers.",
    "Defense officials confirm regular operational activities as part of standard protocols.",
    "Strategic assessments indicate shifting dynamics in Middle East geopolitics.",
    "Intelligence reports highlight concerns about regional stability and military movements.",
    "Experts warn about risks of miscalculation in current geopolitical environment.",
]

PLATFORMS = ["Reddit", "Facebook", "Twitter", "News Site"]
SUBREDDITS = ["worldnews", "politics", "geopolitics", "news", "military"]
AUTHORS_PATTERNS = [
    "news_source_{}", "user_{}", "journalist_{}", "analyst_{}"
]


def create_image_placeholder(index, label):
    """Create placeholder image file."""
    filename = f"{label}_entry_{index:04d}.png"
    filepath = os.path.join(IMAGES_DIR, filename)
    
    try:
        from PIL import Image, ImageDraw, ImageFont
        
        # Create simple image
        width, height = 800, 450
        img = Image.new("RGB", (width, height))
        draw = ImageDraw.Draw(img)
        
        # Background color based on real/fake
        if label == "real":
            color_start = (50, 100, 150)  # Blue
            color_end = (100, 150, 200)
        else:
            color_start = (150, 50, 50)   # Red
            color_end = (200, 100, 100)
        
        # Gradient background
        for y in range(height):
            r = int(color_start[0] + (color_end[0] - color_start[0]) * y / height)
            g = int(color_start[1] + (color_end[1] - color_start[1]) * y / height)
            b = int(color_start[2] + (color_end[2] - color_start[2]) * y / height)
            draw.line([(0, y), (width, y)], fill=(r, g, b))
        
        # Add text
        try:
            font = ImageFont.truetype("arial.ttf", 20)
        except:
            font = ImageFont.load_default()
        
        text = f"Entry {index:04d} - {label.upper()}"
        draw.text((50, 200), text, fill=(255, 255, 255), font=font)
        
        img.save(filepath, "PNG")
        return filepath
    
    except Exception as e:
        # Create minimal PNG
        png_bytes = bytes([
            0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A, 0x00, 0x00, 0x00, 0x0D,
            0x49, 0x48, 0x44, 0x52, 0x00, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x01,
            0x08, 0x02, 0x00, 0x00, 0x00, 0x90, 0x77, 0x53, 0xDE, 0x00, 0x00, 0x00,
            0x0C, 0x49, 0x44, 0x41, 0x54, 0x08, 0x99, 0x63, 0xF8, 0xCF, 0xC0, 0x00,
            0x00, 0x00, 0x03, 0x00, 0x01, 0x7B, 0x19, 0x00, 0x31, 0x00, 0x00, 0x00,
            0x00, 0x49, 0x45, 0x4E, 0x44, 0xAE, 0x42, 0x60, 0x82
        ])
        with open(filepath, "wb") as f:
            f.write(png_bytes)
        return filepath


def generate_fake_post_text(topic):
    """Generate fake post text using Gemini."""
    try:
        prompt = f"""Generate a fake news article about: {topic}
        Make it realistic but completely fictional.
        Include specific false details (dates, numbers, locations).
        Return as JSON: {{"title": "...", "content": "..."}}"""
        
        response = client.models.generate_content(
            model="models/gemini-2.5-flash",
            contents=prompt,
        )
        
        try:
            text = response.text.strip()
            start = text.find("{")
            end = text.rfind("}") + 1
            if start >= 0 and end > start:
                json_str = text[start:end]
                return json.loads(json_str)
        except:
            pass
        
        return {
            "title": f"BREAKING: {topic}",
            "content": response.text[:300] if response.text else "News content here"
        }
    
    except Exception as e:
        return {
            "title": f"Fake news: {topic}",
            "content": "This is a placeholder fake article due to API limitations."
        }


def create_50_entries():
    """Create 50 labeled entries (25 real + 25 fake)."""
    
    print("""
╔════════════════════════════════════════════════════════════╗
║      Creating 50 LABELED Entries with Local Image Paths     ║
║      25 Real + 25 Fake with Gemini AI                       ║
╚════════════════════════════════════════════════════════════╝
    """)
    
    all_entries = []
    
    # Create 25 real entries
    print("\n[1/3] Creating 25 REAL entries...\n")
    for i in range(25):
        entry = {
            "id": f"entry_{i+1:04d}",
            "label": "real",
            "platform": random.choice(PLATFORMS[:-1]),  # Reddit or Facebook
            "author": random.choice(AUTHORS_PATTERNS).format(random.randint(100, 9999)),
            "title": random.choice(REAL_POSTS_TEMPLATES),
            "content": random.choice(REAL_CONTENT_TEMPLATES),
            "date": (datetime.now() - timedelta(days=random.randint(1, 60))).isoformat(),
            "url": f"https://example.com/real/{i+1}",
            "likes": str(random.randint(100, 10000)),
            "comments": str(random.randint(10, 500)),
            "shares": str(random.randint(5, 200)),
            "subreddit": random.choice(SUBREDDITS),
            "image_url": f"https://example.com/images/{i+1}.jpg",
            "local_image_path": os.path.abspath(create_image_placeholder(i+1, "real")),
        }
        all_entries.append(entry)
        if (i + 1) % 5 == 0:
            print(f"  ✓ Created {i+1}/25 real entries")
    
    # Create 25 fake entries
    print("\n[2/3] Creating 25 FAKE entries using AI...\n")
    for i in range(25):
        print(f"  Generating fake entry {i+1}/25...")
        
        topic = random.choice(FAKE_TOPICS)
        post = generate_fake_post_text(topic)
        
        entry = {
            "id": f"entry_{25+i+1:04d}",
            "label": "fake",
            "platform": random.choice(PLATFORMS),
            "author": f"user_{random.randint(10000, 99999)}",
            "title": post.get("title", f"Fake news about {topic}"),
            "content": post.get("content", "This is generated fake content."),
            "date": (datetime.now() - timedelta(days=random.randint(1, 60))).isoformat(),
            "url": f"https://fakenews.fake/{i+1}",
            "likes": str(random.randint(100, 50000)),
            "comments": str(random.randint(10, 1000)),
            "shares": str(random.randint(5, 300)),
            "subreddit": random.choice(SUBREDDITS),
            "image_url": "",  # Fake has no external URL
            "local_image_path": os.path.abspath(create_image_placeholder(25+i+1, "fake")),
        }
        all_entries.append(entry)
    
    print(f"\n  ✓ Created 25 fake entries")
    
    # Shuffle
    print("\n[3/3] Shuffle and save to CSV...\n")
    random.shuffle(all_entries)
    
    # Re-assign sequential IDs
    for i, entry in enumerate(all_entries, 1):
        entry["id"] = f"entry_{i:04d}"
    
    # Save CSV
    csv_path = os.path.join(OUTPUT_DIR, "labeled_dataset_50_ai.csv")
    fieldnames = [
        "id", "label", "platform", "author", "title", "content",
        "date", "url", "likes", "comments", "shares", "subreddit",
        "image_url", "local_image_path"
    ]
    
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for entry in all_entries:
            writer.writerow(entry)
    
    # Display summary
    real_count = sum(1 for e in all_entries if e["label"] == "real")
    fake_count = sum(1 for e in all_entries if e["label"] == "fake")
    with_images = sum(1 for e in all_entries if e.get("local_image_path", ""))
    
    print("╔════════════════════════════════════════════════════════════╗")
    print("║              ✅ DATASET CREATED SUCCESSFULLY!              ║")
    print("╠════════════════════════════════════════════════════════════╣")
    print(f"║  Total entries:          {len(all_entries):>5}                                  ║")
    print(f"║  Real posts (labeled):   {real_count:>5} ({100*real_count/len(all_entries):.0f}%)                    ║")
    print(f"║  Fake posts (labeled):   {fake_count:>5} ({100*fake_count/len(all_entries):.0f}%)                    ║")
    print(f"║  With local images:      {with_images:>5} (100%)                   ║")
    print("║                                                                ║")
    print(f"║  CSV File: labeled_dataset_50_ai.csv                        ║")
    print(f"║  Image Dir: labeled_data_generator/images/                  ║")
    print("╚════════════════════════════════════════════════════════════╝")
    
    # Display sample
    print("\n📊 SAMPLE CSV ROWS:\n")
    print("-" * 140)
    print(f"{'ID':<12} {'Label':<6} {'Platform':<12} {'Title':<45} {'Local Path':<50}")
    print("-" * 140)
    for entry in all_entries[:5]:
        title = entry["title"][:42] + "..." if len(entry["title"]) > 42 else entry["title"]
        path = os.path.basename(entry["local_image_path"])[:47] + "..." if len(os.path.basename(entry["local_image_path"])) > 47 else os.path.basename(entry["local_image_path"])
        print(f"{entry['id']:<12} {entry['label']:<6} {entry['platform']:<12} {title:<45} {path:<50}")
    print("-" * 140)
    
    print(f"\n✅ CSV saved to: {csv_path}")
    print(f"📁 Images saved to: {IMAGES_DIR}")
    print(f"\n🎉 All 50 entries created with LOCAL image paths!")
    
    return csv_path


if __name__ == "__main__":
    try:
        csv_path = create_50_entries()
        print(f"\n✨ Done! Dataset ready for AI training.")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
