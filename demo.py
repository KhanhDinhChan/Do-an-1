"""
demo.py - Demo đơn giản sử dụng API từ config.py
Chạy script này để test toàn bộ quy trình từ dữ liệu thật đến CSV
"""
import os
import sys
import pandas as pd

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def demo_real_data():
    """Demo: Cào và xử lý dữ liệu thật."""
    print("\n" + "="*60)
    print("DEMO 1: Scraping Real Data")
    print("="*60 + "\n")
    
    from labeled_data_generator.real_data_scraper import scrape_reddit
    
    print("Scraping just 3 Reddit posts for demo...\n")
    data = scrape_reddit(max_posts=3)
    
    if data:
        print(f"\nSuccessfully scraped {len(data)} posts!")
        for i, post in enumerate(data[:3], 1):
            print(f"  {i}. {post['title'][:60]}...")
    else:
        print("No posts scraped (might need Playwright)")
    
    return data


def demo_fake_data():
    """Demo: Tạo dữ liệu giả."""
    print("\n" + "="*60)
    print("DEMO 2: Generating Fake Data with AI")
    print("="*60 + "\n")
    
    from labeled_data_generator.fake_data_generator import (
        generate_fake_post, 
        generate_fake_metadata
    )
    
    print("Generating 2 fake posts using Gemini AI...\n")
    
    fake_posts = []
    for i in range(2):
        print(f"  Post {i+1}:")
        post = generate_fake_post(use_ai=True)
        meta = generate_fake_metadata()
        
        print(f"    Title: {post['title'][:50]}...")
        print(f"    Author: {meta['author']}")
        print(f"    Likes: {meta['likes']}\n")
        
        fake_posts.append({
            **post,
            **meta,
            "label": "fake"
        })
    
    return fake_posts


def demo_full_pipeline():
    """Demo: Đầy đủ quy trình tạo CSV."""
    print("\n" + "="*60)
    print("DEMO 3: Full Pipeline - Create CSV")
    print("="*60 + "\n")
    
    import config
    from labeled_data_generator.real_data_scraper import scrape_reddit, scrape_facebook
    from labeled_data_generator.fake_data_generator import generate_fake_data
    import csv
    from datetime import datetime
    
    print("Creating a small dataset with 2 real + 2 fake posts...\n")
    
    # Scrape real
    print("[1/3] Scraping REAL data...")
    real_data = scrape_reddit(max_posts=2)
    if not real_data:
        print("  Could not scrape real data, continuing...\n")
        real_data = []
    else:
        print(f"  ✓ Got {len(real_data)} real posts\n")
    
    # Generate fake
    print("[2/3] Generating FAKE data...")
    fake_data = generate_fake_data(count=2, use_imagen=False)
    print(f"  ✓ Generated {len(fake_data)} fake posts\n")
    
    # Merge and save
    print("[3/3] Creating CSV output...")
    all_data = real_data + fake_data
    
    output_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "demo_dataset.csv"
    )
    
    fieldnames = [
        "label", "platform", "title", "content", "date", "url",
        "likes", "comments", "author", "image_url", "local_image_path"
    ]
    
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in all_data:
            filtered = {k: row.get(k, "") for k in fieldnames}
            writer.writerow(filtered)
    
    print(f"  ✓ Saved {len(all_data)} entries to demo_dataset.csv\n")
    
    # Display
    print("[Summary]")
    print(f"  Real posts: {len(real_data)}")
    print(f"  Fake posts: {len(fake_data)}")
    print(f"  Total: {len(all_data)}")
    print(f"  Output: {output_path}\n")
    
    return output_path


def main():
    """Run all demos."""
    print("""
╔════════════════════════════════════════════════════════════╗
║         LABELED DATA GENERATOR - DEMO                      ║
║     Using Gemini API from config.py                        ║
╚════════════════════════════════════════════════════════════╝
    """)
    
    try:
        # Demo 1: Real data
        real_data = demo_real_data()
        
        # Demo 2: Fake data
        fake_data = demo_fake_data()
        
        # Demo 3: Full pipeline
        csv_path = demo_full_pipeline()
        
        print("\n✅ DEMO COMPLETE!")
        print("\nNext steps:")
        print("  1. Run full setup: python labeled_data_generator/setup.py")
        print("  2. Generate full dataset: python labeled_data_generator/main.py")
        print("  3. Check demo_dataset.csv for results")
        
        return 0
    
    except Exception as e:
        print(f"\n❌ DEMO FAILED: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
