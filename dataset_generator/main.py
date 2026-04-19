"""
main.py - Orchestrator cho Dataset Generator.
Chạy cào dữ liệu thật + tạo dữ liệu giả, gộp thành 1 file CSV duy nhất.
Mục tiêu: 100 bản ghi dữ liệu có gắn nhãn (real/fake).
Tất cả hình ảnh được lưu cục bộ và CSV trỏ tới đường dẫn cục bộ.
"""
import os
import sys
import csv
import random
import time
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGES_DIR = os.path.join(BASE_DIR, "images")
os.makedirs(IMAGES_DIR, exist_ok=True)

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def print_banner():
    print("""
╔══════════════════════════════════════════════════════════════╗
║          AI TRAINING DATASET GENERATOR                       ║
║          US-Iran Conflict - Labeled Dataset                   ║
║          Target: 100 entries (Real + Fake)                    ║
╚══════════════════════════════════════════════════════════════╝
    """)


def verify_environment():
    """Check all required dependencies."""
    print("[1/4] Verifying environment...")
    
    errors = []
    
    # Check Playwright
    try:
        from playwright.sync_api import sync_playwright
        print("  [OK] Playwright installed")
    except ImportError:
        errors.append("Playwright not installed. Run: pip install playwright && playwright install chromium")
    
    # Check Google GenAI
    try:
        from google import genai
        print("  [OK] Google GenAI SDK installed")
    except ImportError:
        errors.append("Google GenAI not installed. Run: pip install google-genai")
    
    # Check config
    try:
        import config
        if config.GEMINI_API_KEY:
            print(f"  [OK] Gemini API key found: {config.GEMINI_API_KEY[:10]}...")
        else:
            errors.append("GEMINI_API_KEY is empty in config.py")
    except ImportError:
        errors.append("config.py not found in parent directory")
    
    # Check Pillow (for fallback images)
    try:
        from PIL import Image
        print("  [OK] Pillow (PIL) installed")
    except ImportError:
        print("  [INFO] Pillow not installed - will use minimal image fallback")
    
    if errors:
        print("\n  [ERRORS]:")
        for err in errors:
            print(f"    - {err}")
        return False
    
    print("  All checks passed!\n")
    return True


def check_imagen_model():
    """Check if Imagen is available."""
    print("[2/4] Checking Gemini Imagen availability...")
    try:
        from generator import check_imagen_availability
        available = check_imagen_availability()
        if available:
            print("  Imagen 3.0 is available - will generate AI images!\n")
        else:
            print("  Imagen not available - will use fallback image methods.\n")
        return available
    except Exception as e:
        print(f"  [WARN] Could not check Imagen: {e}\n")
        return False


def run_scraper(target_count):
    """Run the real data scraper."""
    print(f"[3/4] Scraping real data (target: {target_count} posts)...")
    try:
        from scraper import scrape_all
        real_data = scrape_all(target_count=target_count)
        print(f"  Collected {len(real_data)} real entries.\n")
        return real_data
    except Exception as e:
        print(f"  [ERR] Scraper failed: {e}")
        print("  Continuing with fake data only...\n")
        return []


def run_generator(target_count, use_imagen=True):
    """Run the fake data generator."""
    print(f"[4/4] Generating fake data (target: {target_count} entries)...")
    try:
        from generator import generate_fake_data
        fake_data = generate_fake_data(count=target_count, use_imagen=use_imagen)
        print(f"  Generated {len(fake_data)} fake entries.\n")
        return fake_data
    except Exception as e:
        print(f"  [ERR] Generator failed: {e}")
        return []


def merge_and_save(real_data, fake_data, filename="labeled_dataset.csv"):
    """Merge real and fake data, shuffle, and save to final CSV."""
    filepath = os.path.join(BASE_DIR, filename)
    
    all_data = real_data + fake_data
    
    # Shuffle to mix real and fake
    random.shuffle(all_data)
    
    # Re-assign sequential IDs
    for i, row in enumerate(all_data):
        row["id"] = f"entry_{i+1:04d}"
    
    fieldnames = [
        "id", "platform", "title", "content", "date", "url",
        "likes", "comments", "shares", "subreddit",
        "image_url", "local_image_path", "label"
    ]
    
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in all_data:
            # Ensure all fields exist
            for field in fieldnames:
                if field not in row:
                    row[field] = ""
            writer.writerow(row)
    
    return filepath, all_data


def print_summary(all_data, filepath):
    """Print a summary of the generated dataset."""
    total = len(all_data)
    real_count = sum(1 for d in all_data if d["label"] == "real")
    fake_count = sum(1 for d in all_data if d["label"] == "fake")
    
    reddit_count = sum(1 for d in all_data if d["platform"] == "Reddit")
    fb_count = sum(1 for d in all_data if d["platform"] == "Facebook")
    
    with_images = sum(1 for d in all_data if d.get("local_image_path", ""))
    
    print(f"""
╔══════════════════════════════════════════════════════════════╗
║                    DATASET SUMMARY                            ║
╠══════════════════════════════════════════════════════════════╣
║  Total entries:          {total:>5}                                  ║
║  Real (labeled):         {real_count:>5}                                  ║
║  Fake (labeled):         {fake_count:>5}                                  ║
║                                                                ║
║  Platform breakdown:                                           ║
║    Reddit:               {reddit_count:>5}                                  ║
║    Facebook:             {fb_count:>5}                                  ║
║                                                                ║
║  Entries with images:    {with_images:>5}                                  ║
║                                                                ║
║  Output file: {os.path.basename(filepath):<44}  ║
║  Images dir:  {os.path.basename(IMAGES_DIR) + '/':<44}  ║
╚══════════════════════════════════════════════════════════════╝
    """)


def main():
    """Main orchestrator function."""
    print_banner()
    
    TOTAL_TARGET = 100
    
    # Step 1: Verify environment
    if not verify_environment():
        print("\n[ABORT] Please fix the errors above and try again.")
        return
    
    # Step 2: Check Imagen availability
    use_imagen = check_imagen_model()
    
    # Step 3: Calculate split
    # Try to get ~50 real and ~50 fake. 
    # If scraping returns fewer, generate more fake to compensate.
    REAL_TARGET = 50
    FAKE_TARGET = 50
    
    # Step 4: Scrape real data
    real_data = run_scraper(target_count=REAL_TARGET)
    
    # Step 5: Adjust fake target if needed
    actual_real = len(real_data)
    adjusted_fake_target = TOTAL_TARGET - actual_real
    if adjusted_fake_target < FAKE_TARGET:
        adjusted_fake_target = FAKE_TARGET  # Minimum 50 fake
    
    print(f"  Real data collected: {actual_real}")
    print(f"  Fake data to generate: {adjusted_fake_target}")
    print()
    
    # Step 6: Generate fake data
    fake_data = run_generator(target_count=adjusted_fake_target, use_imagen=use_imagen)
    
    # Step 7: Merge and save
    filepath, all_data = merge_and_save(real_data, fake_data)
    
    # Step 8: Summary
    print_summary(all_data, filepath)
    
    print(f"[DONE] Dataset saved to: {filepath}")
    print(f"[DONE] Images saved to: {IMAGES_DIR}")
    print(f"\nCSV columns:")
    print("  id, platform, title, content, date, url, likes, comments, shares, subreddit, image_url, local_image_path, label")
    print(f"\n'local_image_path' column contains absolute paths to images saved on your machine.")


if __name__ == "__main__":
    start_time = time.time()
    main()
    elapsed = time.time() - start_time
    print(f"\nTotal execution time: {elapsed/60:.1f} minutes")
