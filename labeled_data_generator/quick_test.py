"""
quick_test.py - Quick test tạo 20 dữ liệu (thay vì 100)
"""
import os
import sys
import csv
import random
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
IMAGES_DIR = os.path.join(BASE_DIR, "images")
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(IMAGES_DIR, exist_ok=True)

def quick_test():
    """Tạo nhanh 20 dữ liệu cho test."""
    print("""
╔════════════════════════════════════════════════════════════╗
║     QUICK TEST - Creating 20 Sample Entries                ║
║     (Real + Fake with local image paths)                   ║
╚════════════════════════════════════════════════════════════╝
    """)
    
    print("\n[1/3] Preparing real data samples...\n")
    
    # Sample real data
    real_data = [
        {
            "id": f"entry_0001",
            "label": "real",
            "platform": "Reddit",
            "author": "redditor_2451",
            "title": "US Iran military tensions escalate in Gulf region",
            "content": "According to recent reports, military movements in the Middle East indicate heightened tensions between US and Iranian forces.",
            "date": "2025-03-15T10:30:00",
            "url": "https://reddit.com/r/worldnews/post_001",
            "likes": "5420",
            "comments": "342",
            "shares": "120",
            "subreddit": "worldnews",
            "image_url": "https://example.com/image1.jpg",
            "local_image_path": os.path.join(IMAGES_DIR, "real_sample_001.png"),
        },
        {
            "id": f"entry_0002",
            "label": "real",
            "platform": "Facebook",
            "author": "NewsNetwork_789",
            "title": "Latest developments in Middle East conflict",
            "content": "Breaking news: New intelligence reports suggest ongoing military operations in the region.",
            "date": "2025-03-16T14:22:00",
            "url": "https://facebook.com/post_002",
            "likes": "8934",
            "comments": "567",
            "shares": "234",
            "subreddit": "N/A",
            "image_url": "",
            "local_image_path": os.path.join(IMAGES_DIR, "real_sample_002.png"),
        },
    ]
    
    print(f"✓ Created {len(real_data)} sample real entries\n")
    
    print("[2/3] Generating fake data with AI...\n")
    
    # Generate fake data using AI
    from labeled_data_generator.fake_data_generator import (
        generate_fake_post,
        generate_fake_metadata,
        generate_image_placeholder
    )
    
    fake_data = []
    for i in range(10):  # 10 fake entries
        print(f"  Fake post {i+1}/10...")
        post = generate_fake_post(use_ai=True)
        meta = generate_fake_metadata()
        
        # Generate placeholder image
        image_path = generate_image_placeholder(post.get("content", "")[:100], i)
        
        result = {
            "id": f"entry_{len(real_data) + i + 1:04d}",
            "label": "fake",
            "platform": random.choice(["Facebook", "Reddit", "Blog"]),
            "author": meta["author"],
            "title": post.get("title", "Untitled"),
            "content": post.get("content", ""),
            "date": meta["date"],
            "url": f"https://fakenews-{i+1:04d}.fake",
            "likes": meta["likes"],
            "comments": meta["comments"],
            "shares": meta["shares"],
            "subreddit": meta["subreddit"],
            "image_url": "",
            "local_image_path": image_path,  # ← Local path
        }
        fake_data.append(result)
    
    print(f"\n✓ Generated {len(fake_data)} fake entries\n")
    
    print("[3/3] Creating CSV with local image paths...\n")
    
    # Combine
    all_data = real_data + fake_data
    random.shuffle(all_data)
    
    # Save CSV
    csv_path = os.path.join(OUTPUT_DIR, "quick_test_dataset.csv")
    fieldnames = [
        "id", "label", "platform", "author", "title", "content",
        "date", "url", "likes", "comments", "shares", "subreddit",
        "image_url", "local_image_path"
    ]
    
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in all_data:
            # Ensure all fields exist
            for field in fieldnames:
                if field not in row:
                    row[field] = ""
            writer.writerow(row)
    
    print(f"✓ Saved CSV to: {csv_path}\n")
    
    # Display summary
    real_count = sum(1 for d in all_data if d["label"] == "real")
    fake_count = sum(1 for d in all_data if d["label"] == "fake")
    
    with_images = sum(1 for d in all_data if d.get("local_image_path", ""))
    
    print("╔════════════════════════════════════════════════════════════╗")
    print("║               QUICK TEST RESULTS                          ║")
    print("╠════════════════════════════════════════════════════════════╣")
    print(f"║  Total entries:          {len(all_data):>5}                                  ║")
    print(f"║  Real posts (labeled):   {real_count:>5}                                  ║")
    print(f"║  Fake posts (labeled):   {fake_count:>5}                                  ║")
    print(f"║  With local images:      {with_images:>5}                                  ║")
    print("║                                                                ║")
    print(f"║  CSV file: quick_test_dataset.csv                            ║")
    print(f"║  Images: labeled_data_generator/images/                      ║")
    print("╚════════════════════════════════════════════════════════════╝")
    
    # Display sample row
    print("\n📊 SAMPLE CSV ROW:")
    print("-" * 120)
    sample = all_data[0]
    for field in fieldnames:
        value = sample.get(field, "")
        if len(str(value)) > 80:
            value = str(value)[:77] + "..."
        print(f"  {field:.<20} {value}")
    print("-" * 120)
    
    print(f"\n✅ SUCCESS! Dataset ready at: {csv_path}")
    print(f"\n📁 File Structure:")
    print(f"  labeled_data_generator/")
    print(f"  ├── output/")
    print(f"  │   └── quick_test_dataset.csv  ← 📋 DATASET CSV")
    print(f"  └── images/")
    print(f"      ├── real_sample_*.png")
    print(f"      └── fake_*.jpg")
    
    return csv_path


if __name__ == "__main__":
    try:
        csv_path = quick_test()
        print("\n🎉 Quick test completed successfully!")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
