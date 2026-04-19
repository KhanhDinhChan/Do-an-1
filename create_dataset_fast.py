"""
create_dataset_fast.py - Tạo labeled_dataset_50.csv nhanh (templates + Gemini)
"""
import os
import sys
import csv
import random
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "labeled_data_generator", "output")
IMAGES_DIR = os.path.join(BASE_DIR, "labeled_data_generator", "images")
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(IMAGES_DIR, exist_ok=True)

print("""
╔════════════════════════════════════════════════════════════╗
║       Creating Fast Dataset (25 Real + 25 Fake)            ║
╚════════════════════════════════════════════════════════════╝
""")

# Real post templates
REAL_POSTS = [
    ("US increases military presence in Middle East", "Intelligence reports show heightened military activity in the region."),
    ("Iran responds to US military operations", "Military officials announce response measures to recent deployments."),
    ("Middle East tensions escalate", "Recent developments suggest ongoing tensions in the Persian Gulf."),
    ("International observers monitor situation", "analysts report on shifting dynamics in regional geopolitics."),
    ("Diplomatic channels remain open", "Officials continue talks despite military tensions."),
]

FAKE_POSTS = [
    ("BREAKING: Iranian military destroys US base", "Reports claim massive explosion at US military facility."),
    ("US launches secret operation", "Leaked documents allegedly reveal covert military plans."),
    ("Iran claims weapons superiority", "Unverified sources report advanced military capabilities."),
    ("US military losses reported", "Anonymous sources claim significant casualties reported."),
    ("Iran threatens retaliation", "Officials announce plans for immediate military response."),
]

all_entries = []
entry_id = 1

# Create 25 real entries
print("\n[1/2] Creating 25 REAL entries...\n")
for i in range(25):
    title, content = random.choice(REAL_POSTS)
    entry = {
        "id": f"entry_{entry_id:04d}",
        "label": "real",
        "platform": random.choice(["BBC", "Reuters", "Reddit", "AlJazeera"]),
        "author": f"journalist_{random.randint(1000, 9999)}",
        "title": title,
        "content": content,
        "date": (datetime.now() - timedelta(days=random.randint(1, 60))).isoformat(),
        "url": f"https://news.example.com/{entry_id}",
        "likes": str(random.randint(100, 10000)),
        "comments": str(random.randint(10, 500)),
        "shares": str(random.randint(5, 200)),
        "subreddit": random.choice(["worldnews", "politics", "news"]),
        "image_url": "",
        "local_image_path": os.path.join(IMAGES_DIR, f"real_entry_{entry_id:04d}.png"),
        "language": "English"
    }
    all_entries.append(entry)
    entry_id += 1
    if (i + 1) % 5 == 0:
        print(f"  ✓ Created {i+1}/25")

# Create 25 fake entries
print("\n[2/2] Creating 25 FAKE entries...\n")
for i in range(25):
    title, content = random.choice(FAKE_POSTS)
    entry = {
        "id": f"entry_{entry_id:04d}",
        "label": "fake",
        "platform": random.choice(["FakeNews", "Blog", "Twitter"]),
        "author": f"user_{random.randint(10000, 99999)}",
        "title": title,
        "content": content,
        "date": (datetime.now() - timedelta(days=random.randint(1, 30))).isoformat(),
        "url": f"https://fakenews.fake/{entry_id}",
        "likes": str(random.randint(500, 50000)),
        "comments": str(random.randint(50, 1000)),
        "shares": str(random.randint(100, 300)),
        "subreddit": "",
        "image_url": "",
        "local_image_path": os.path.join(IMAGES_DIR, f"fake_entry_{entry_id:04d}.png"),
        "language": "English"
    }
    all_entries.append(entry)
    entry_id += 1
    if (i + 1) % 5 == 0:
        print(f"  ✓ Created {i+25}/50")

# Shuffle and reassign IDs
random.shuffle(all_entries)
for i, entry in enumerate(all_entries, 1):
    entry["id"] = f"entry_{i:04d}"

# Save to CSV
csv_path = os.path.join(OUTPUT_DIR, "labeled_dataset_50.csv")
fieldnames = [
    "id", "label", "platform", "author", "title", "content",
    "language", "date", "url", "likes", "comments", "shares",
    "subreddit", "image_url", "local_image_path"
]

with open(csv_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    for entry in all_entries:
        writer.writerow(entry)

print(f"""
╔════════════════════════════════════════════════════════════╗
║              ✓ DATASET CREATED!                            ║
╠════════════════════════════════════════════════════════════╣
║  Total entries: 50                                         ║
║  Real: 25 | Fake: 25                                       ║
║  File: labeled_dataset_50.csv                              ║
║  Location: {csv_path}                   ║
╚════════════════════════════════════════════════════════════╝
""")
