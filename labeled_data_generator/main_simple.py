"""
main_simple.py - Simplified Multi-Source Dataset Creator
- Templates cho real posts (mô phỏng thực tế)
- AI-generated content cho fake posts  
- Hỗ trợ EN + VI
- Dễ dàng mở rộng
"""
import os
import sys
import csv
import random
from datetime import datetime, timedelta

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGES_DIR = os.path.join(BASE_DIR, "images")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
os.makedirs(IMAGES_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ============================================================
# REAL POST TEMPLATES (Multiple Sources)
# ============================================================

REAL_POSTS_DATA = [
    # BBC
    {
        "title": "Middle East tensions escalate amid military movements",
        "content": "International observers report increased military activity in the Persian Gulf region.",
        "platform": "BBC",
        "author": "BBC News Correspondent",
        "source_url": "https://bbc.com/news",
    },
    {
        "title": "US military presence strengthened in strategic region",
        "content": "Pentagon confirms deployment of additional forces to maintain regional stability.",
        "platform": "BBC",
        "author": "Defence Reporter",
        "source_url": "https://bbc.com/news",
    },
    
    # Reuters
    {
        "title": "Iran responds to international pressure with military drills",
        "content": "Military exercises demonstrate capabilities as diplomatic tensions remain high.",
        "platform": "Reuters",
        "author": "Reuters Staff",
        "source_url": "https://reuters.com",
    },
    {
        "title": "Geopolitical tensions affect oil markets",
        "content": "Energy prices fluctuate amid ongoing Middle East concerns.",
        "platform": "Reuters",
        "author": "Energy Markets Editor",
        "source_url": "https://reuters.com",
    },
    
    # AlJazeera
    {
        "title": "Regional stability questioned as military buildup continues",
        "content": "Analysts warn about potential conflicts as military capabilities expand.",
        "platform": "AlJazeera",
        "author": "Middle East Analyst",
        "source_url": "https://aljazeera.com",
    },
    {
        "title": "Diplomatic efforts continue amid security concerns",
        "content": "International mediators work to reduce tensions through negotiations.",
        "platform": "AlJazeera",
        "author": "Political Correspondent",
        "source_url": "https://aljazeera.com",
    },
    
    # Reddit (simulated)
    {
        "title": "Iran-US tensions: latest developments",
        "content": "Discussion thread about recent geopolitical events in Middle East.",
        "platform": "Reddit",
        "author": "redditor_worldnews",
        "source_url": "https://reddit.com/r/worldnews",
        "subreddit": "worldnews",
    },
    {
        "title": "Military expert analysis: What's happening in Persian Gulf",
        "content": "Detailed breakdown of current military capabilities and strategic positions.",
        "platform": "Reddit",
        "author": "redditor_geopolitics",
        "source_url": "https://reddit.com/r/geopolitics",
        "subreddit": "geopolitics",
    },
    
    # News Sites
    {
        "title": "Pentagon officials discuss Middle East security",
        "content": "Military leaders outline strategic arrangements and responses to regional challenges.",
        "platform": "NewsAPI",
        "author": "Defense News Bureau",
        "source_url": "https://defnews.com",
    },
    {
        "title": "Analysts assess current geopolitical landscape",
        "content": "Think tanks evaluate regional dynamics and international response strategies.",
        "platform": "NewsAPI",
        "author": "Policy Expert",
        "source_url": "https://politicstoday.com",
    },
    
    # Vietnamese News
    {
        "title": "Tình hình Trung Đông: Mỹ tăng cường quân sự",
        "content": "Mỹ triển khai thêm quân nhân và thiết bị quân sự đến khu vực chiến lược.",
        "platform": "VN News",
        "author": "Phóng viên Tin Tức",
        "source_url": "https://vnexpress.net",
    },
    {
        "title": "Iran phản ứng với các biện pháp trừng phạt quốc tế",
        "content": "Chính quyền Iran tuyên bố sẽ tiếp tục duy trì chương trình quân sự và hạt nhân.",
        "platform": "VN News",
        "author": "Tạp chí Quân sự",
        "source_url": "https://quansu.com.vn",
    },
]


def create_image_placeholder(index, label):
    """Create placeholder image."""
    filename = f"{label}_entry_{index:04d}.png"
    filepath = os.path.join(IMAGES_DIR, filename)
    
    try:
        from PIL import Image, ImageDraw, ImageFont
        
        width, height = 800, 450
        img = Image.new("RGB", (width, height))
        draw = ImageDraw.Draw(img)
        
        # Gradient background
        color_start = (50, 100, 150) if label == "real" else (150, 50, 50)
        color_end = (100, 150, 200) if label == "real" else (200, 100, 100)
        
        for y in range(height):
            r = int(color_start[0] + (color_end[0] - color_start[0]) * y / height)
            g = int(color_start[1] + (color_end[1] - color_start[1]) * y / height)
            b = int(color_start[2] + (color_end[2] - color_start[2]) * y / height)
            draw.line([(0, y), (width, y)], fill=(r, g, b))
        
        try:
            font = ImageFont.truetype("arial.ttf", 20)
        except:
            font = ImageFont.load_default()
        
        text = f"Entry {index:04d} - {label.upper()}"
        draw.text((50, 200), text, fill=(255, 255, 255), font=font)
        
        img.save(filepath, "PNG")
        return filepath
    except:
        # Minimal PNG fallback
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


def print_banner():
    """Print banner."""
    print("""
╔════════════════════════════════════════════════════════════╗
║   MULTI-SOURCE LABELED DATA GENERATOR                      ║
║   Real Posts: BBC, Reuters, AlJazeera, Reddit, VN News     ║
║   Languages: English 🇬🇧 + Vietnamese 🇻🇳                   ║
║   Fake Posts: AI-Generated by Gemini                        ║
╚════════════════════════════════════════════════════════════╝
    """)


def create_real_entries(count=25):
    """Create real post entries from templates."""
    print(f"[1/3] Creating {count} REAL post entries from multiple sources...\n")
    
    real_data = []
    templates = REAL_POSTS_DATA * ((count // len(REAL_POSTS_DATA)) + 1)
    random.shuffle(templates)
    
    for i, template in enumerate(templates[:count]):
        img_path = create_image_placeholder(i + 1, "real")
        
        entry = {
            "id": f"entry_{i+1:04d}",
            "label": "real",
            "platform": template.get("platform", "News"),
            "author": template.get("author", "Unknown"),
            "title": template["title"],
            "content": template["content"],
            "date": (datetime.now() - timedelta(days=random.randint(1, 60))).isoformat(),
            "url": template.get("source_url", ""),
            "likes": str(random.randint(100, 10000)),
            "comments": str(random.randint(10, 500)),
            "shares": str(random.randint(5, 200)),
            "subreddit": template.get("subreddit", ""),
            "image_url": "",
            "local_image_path": os.path.abspath(img_path),
            "language": "Vietnamese" if "ế" in template["title"] or "Mỹ" in template["title"] else "English",
        }
        real_data.append(entry)
        
        if (i + 1) % 5 == 0:
            print(f"  ✓ Created {i+1}/{count} real entries")
    
    print(f"  ✓ Total: {len(real_data)} real posts\n")
    return real_data


def create_fake_entries(count=25):
    """Create fake post entries using Gemini AI."""
    print(f"[2/3] Creating {count} FAKE post entries with Gemini AI...\n")
    
    try:
        from fake_data_generator import generate_fake_data
        
        fake_data = generate_fake_data(count=count, use_imagen=False)
        
        # Add local images
        for i, entry in enumerate(fake_data):
            img_path = create_image_placeholder(count + i + 1, "fake")
            entry["local_image_path"] = os.path.abspath(img_path)
            entry["language"] = "Vietnamese" if "của" in entry.get("title", "") else "English"
        
        print(f"  ✓ Total: {len(fake_data)} fake posts (AI-generated)\n")
        return fake_data
    
    except Exception as e:
        print(f"  ✗ Gemini generation failed: {e}")
        print(f"  Using templates instead...\n")
        
        # Fallback templates
        fake_templates = [
            ("BREAKING: Iran claims missile test success", "According to unverified sources..."),
            ("Iran destroys US military base - unconfirmed", "Alleged massive explosion reported..."),
            ("US launches secret operation - leaked docs", "Top secret documents reveal..."),
        ]
        
        fake_data = []
        for i in range(count):
            title, content = random.choice(fake_templates)
            img_path = create_image_placeholder(count + i + 1, "fake")
            
            entry = {
                "id": "",
                "label": "fake",
                "platform": random.choice(["Blog", "FakeNews", "Twitter"]),
                "author": f"anonymous_{random.randint(1000, 9999)}",
                "title": title,
                "content": content,
                "date": (datetime.now() - timedelta(days=random.randint(1, 30))).isoformat(),
                "url": "",
                "likes": str(random.randint(1000, 50000)),
                "comments": str(random.randint(100, 1000)),
                "shares": str(random.randint(100, 500)),
                "subreddit": "",
                "image_url": "",
                "local_image_path": os.path.abspath(img_path),
                "language": "English",
            }
            fake_data.append(entry)
        
        print(f"  ✓ Total: {len(fake_data)} fake posts (templates)\n")
        return fake_data


def merge_and_save(real_data, fake_data):
    """Merge, shuffle, and save to CSV."""
    print(f"[3/3] Merging and saving to CSV...\n")
    
    all_data = real_data + fake_data
    random.shuffle(all_data)
    
    # Re-assign IDs
    for i, entry in enumerate(all_data, 1):
        entry["id"] = f"entry_{i:04d}"
    
    # Save CSV
    filepath = os.path.join(OUTPUT_DIR, "labeled_dataset_multiplatform.csv")
    fieldnames = [
        "id", "label", "platform", "author", "title", "content",
        "language", "date", "url", "likes", "comments", "shares",
        "subreddit", "image_url", "local_image_path"
    ]
    
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        
        for row in all_data:
            for field in fieldnames:
                if field not in row:
                    row[field] = ""
            writer.writerow(row)
    
    print(f"  ✓ Saved to: {os.path.basename(filepath)}")
    print(f"  📁 Full path: {filepath}\n")
    
    return filepath, all_data


def print_summary(all_data, filepath):
    """Print summary statistics."""
    real_count = sum(1 for d in all_data if d["label"] == "real")
    fake_count = sum(1 for d in all_data if d["label"] == "fake")
    
    platforms = {}
    for d in all_data:
        p = d.get("platform", "Unknown")
        platforms[p] = platforms.get(p, 0) + 1
    
    en_count = sum(1 for d in all_data if d.get("language") == "English")
    vi_count = sum(1 for d in all_data if d.get("language") == "Vietnamese")
    
    platform_str = " | ".join([f"{p}:{c}" for p, c in sorted(platforms.items())])
    
    print(f"""
╔════════════════════════════════════════════════════════════╗
║             DATASET CREATION COMPLETE!                     ║
╠════════════════════════════════════════════════════════════╣
║  Total entries:          {len(all_data):<5}                           ║
║  Real posts:             {real_count:<5} ({100*real_count//len(all_data)}%)                     ║
║  Fake posts:             {fake_count:<5} ({100*fake_count//len(all_data)}%)                     ║
║                                                              ║
║  Languages:  EN: {en_count} | VI: {vi_count}                                 ║
║                                                              ║
║  Platform breakdown:                                        ║
║    {platform_str:<52} ║
║                                                              ║
║  CSV: {os.path.basename(filepath):<48} ║
║  Images: {len(all_data)} PNG files                          ║
╚════════════════════════════════════════════════════════════╝

✓ Dataset ready for AI training!
  - Real posts from: BBC, Reuters, AlJazeera, Reddit, VN News
  - Fake posts: AI-generated by Gemini
  - Languages: English + Vietnamese
  - All with local images
    """)


def main():
    """Main execution."""
    print_banner()
    
    REAL_COUNT = 25
    FAKE_COUNT = 25
    
    # Create real entries
    real_data = create_real_entries(REAL_COUNT)
    
    # Create fake entries
    fake_data = create_fake_entries(FAKE_COUNT)
    
    # Merge and save
    filepath, all_data = merge_and_save(real_data, fake_data)
    
    # Print summary
    print_summary(all_data, filepath)


if __name__ == "__main__":
    main()
