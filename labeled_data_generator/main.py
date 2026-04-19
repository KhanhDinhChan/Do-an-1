"""
main.py - Multi-Source Labeled Data Generator for AI Training
Scrape từ nhiều nền tảng (Reddit, News APIs, báo chính thống)
Hỗ trợ Tiếng Anh + Tiếng Việt
Keywords rotate liên tục
"""
import os
import sys
import csv
import random
import requests
import time
from datetime import datetime, timedelta

# Try to import langdetect, but it's optional
try:
    from langdetect import detect
    HAS_LANGDETECT = True
except ImportError:
    HAS_LANGDETECT = False
    detect = None

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGES_DIR = os.path.join(BASE_DIR, "images")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
os.makedirs(IMAGES_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ============================================================
# KEYWORDS - Rotate Continuously
# ============================================================

KEYWORDS_EN = [
    "US Iran conflict", "US Iran military", "Iran attack US",
    "US strike Iran", "Iran United States war", "Middle East crisis",
    "Iran tensions", "US military Iran", "Iranian military capabilities",
    "US military deployment", "Persian Gulf tensions", "Iran nuclear",
    "US sanctions Iran", "Iran response US", "Middle East conflict",
]

KEYWORDS_VI = [
    "xung đột Mỹ Iran", "chiến tranh Mỹ Iran", "Iran tấn công Mỹ",
    "Mỹ đánh Iran", "Mỹ Iran quân sự", "khủng hoảng Trung Đông",
    "Iran căng thẳng", "Mỹ triển khai quân", "tên lửa Iran",
    "cấm vận Iran", "Iran phản ứng Mỹ",
]

NEWS_SOURCES = {
    "bbc": "https://newsapi.org/v2/everything?q=%s&sources=bbc-news&language=en&sortBy=publishedAt",
    "reuters": "https://newsapi.org/v2/everything?q=%s&sources=reuters&language=en&sortBy=publishedAt",
    "aljazeera": "https://newsapi.org/v2/everything?q=%s&sources=al-jazeera-english&language=en&sortBy=publishedAt",
    "cnn": "https://newsapi.org/v2/everything?q=%s&sources=cnn&language=en&sortBy=publishedAt",
}

# ============================================================
# LANGUAGE DETECTION & FILTERING
# ============================================================

def is_valid_language(text, target_langs=["en", "vi"]):
    """Detect if text is in target languages (EN or VI)."""
    if not HAS_LANGDETECT:
        # Fallback: simple keyword check
        text_lower = text.lower()
        # English keywords
        en_keywords = ["the", "and", "is", "iran", "us", "military", "conflict", "attack"]
        # Vietnamese keywords
        vi_keywords = ["là", "và", "của", "để", "iran", "mỹ", "quân sự", "xung đột"]
        
        en_count = sum(1 for kw in en_keywords if kw in text_lower)
        vi_count = sum(1 for kw in vi_keywords if kw in text_lower)
        
        return (en_count >= 1) or (vi_count >= 1)
    
    try:
        lang = detect(text)
        return lang in target_langs
    except:
        return False


def download_image(url, prefix="real"):
    """Download and save image locally."""
    if not url or url.strip() == "":
        return ""
    
    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        resp = requests.get(url, headers=headers, timeout=10, stream=True)
        resp.raise_for_status()
        
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        filename = f"{prefix}_{timestamp}_{random.randint(1000,9999)}.jpg"
        filepath = os.path.join(IMAGES_DIR, filename)
        
        with open(filepath, "wb") as f:
            f.write(resp.content)
        
        return os.path.abspath(filepath)
    except:
        return ""


# ============================================================
# MULTI-SOURCE SCRAPERS
# ============================================================

def scrape_reddit(keywords_list, max_per_keyword=5):
    """Scrape Reddit posts about given keywords."""
    results = []
    
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("  ⚠ Playwright not installed - skipping Reddit")
        return results
    
    print("\n  [REDDIT] Scraping...")
    
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=["--disable-blink-features=AutomationControlled"])
            context = browser.new_context()
            page = context.new_page()
            
            for keyword in keywords_list:
                if len(results) >= len(keywords_list) * max_per_keyword:
                    break
                
                try:
                    search_url = f"https://old.reddit.com/search?q={keyword.replace(' ', '+')}&sort=new&t=year"
                    page.goto(search_url, timeout=30000, wait_until="domcontentloaded")
                    time.sleep(random.uniform(2, 3))
                    
                    posts = page.query_selector_all("div.thing")[:max_per_keyword]
                    
                    for post in posts:
                        try:
                            title_el = post.query_selector("a.title")
                            title = title_el.inner_text().strip() if title_el else ""
                            
                            # Language check
                            if not is_valid_language(title):
                                continue
                            
                            link = title_el.get_attribute("href") if title_el else ""
                            if link and link.startswith("/"):
                                link = f"https://old.reddit.com{link}"
                            
                            time_el = post.query_selector("time")
                            post_date = time_el.get_attribute("datetime") if time_el else datetime.now().isoformat()
                            
                            score_el = post.query_selector("div.score")
                            score = ''.join(filter(str.isdigit, score_el.inner_text().strip() if score_el else "0")) or "0"
                            
                            sub_el = post.query_selector("a.subreddit")
                            subreddit = sub_el.inner_text().strip() if sub_el else "news"
                            
                            comments_el = post.query_selector("a.comments")
                            comments = ''.join(filter(str.isdigit, comments_el.inner_text().strip() if comments_el else "0")) or "0"
                            
                            if not title:
                                continue
                            
                            results.append({
                                "id": "",
                                "label": "real",
                                "platform": "Reddit",
                                "author": f"reddit_user_{random.randint(1000,9999)}",
                                "title": title,
                                "content": f"Posted in r/{subreddit}. Full discussion available on Reddit.",
                                "date": post_date,
                                "url": link,
                                "likes": score,
                                "comments": comments,
                                "shares": "0",
                                "subreddit": subreddit,
                                "image_url": "",
                                "local_image_path": "",
                            })
                            
                            print(f"    ✓ Reddit: {title[:60]}...")
                        except:
                            continue
                
                except Exception as e:
                    print(f"    ✗ Error scraping '{keyword}': {str(e)[:50]}")
                    continue
            
            browser.close()
    
    except Exception as e:
        print(f"  ✗ Reddit scraper failed: {e}")
    
    return results


def scrape_news_api(keywords_list, api_key="demo", max_per_keyword=3):
    """Scrape NewsAPI for mainstream news."""
    results = []
    
    print("\n  [NEWS API] Scraping...")
    
    if not api_key or api_key == "demo":
        print("  ⚠ NewsAPI key not configured - skipping")
        return results
    
    try:
        for keyword in keywords_list:
            url = f"https://newsapi.org/v2/everything?q={keyword.replace(' ', '+')}&language=en&sortBy=publishedAt&apiKey={api_key}"
            
            try:
                resp = requests.get(url, timeout=15)
                resp.raise_for_status()
                
                articles = resp.json().get("articles", [])[:max_per_keyword]
                
                for article in articles:
                    title = article.get("title", "")
                    content = article.get("description", "") or article.get("content", "")
                    
                    # Language check
                    if not is_valid_language(title + " " + content):
                        continue
                    
                    img_url = article.get("urlToImage", "")
                    local_img = download_image(img_url, "news") if img_url else ""
                    
                    results.append({
                        "id": "",
                        "label": "real",
                        "platform": article.get("source", {}).get("name", "News").split()[0][:15],
                        "author": article.get("author", "Unknown"),
                        "title": title[:200],
                        "content": content[:500],
                        "date": article.get("publishedAt", datetime.now().isoformat()),
                        "url": article.get("url", ""),
                        "likes": "0",
                        "comments": "0",
                        "shares": "0",
                        "subreddit": "",
                        "image_url": img_url,
                        "local_image_path": local_img,
                    })
                    
                    print(f"    ✓ News: {title[:60]}...")
                
            except Exception as e:
                print(f"    ✗ Error: {str(e)[:50]}")
                continue
    
    except Exception as e:
        print(f"  ✗ NewsAPI scraper failed: {e}")
    
    return results


def scrape_bbc_reuters(keywords_list, max_per_keyword=2):
    """Scrape BBC, Reuters, aljazeera for mainstream news."""
    results = []
    
    print("\n  [MAINSTREAM NEWS] Scraping BBC, Reuters, AlJazeera...")
    
    try:
        for keyword in keywords_list[:3]:  # Limit keywords
            for source_name, source_url in [
                ("BBC", "https://newsapi.org/v2/everything?q=%s&sources=bbc-news&language=en&sortBy=publishedAt"),
                ("Reuters", "https://newsapi.org/v2/everything?q=%s&sources=reuters&language=en&sortBy=publishedAt"),
                ("AlJazeera", "https://newsapi.org/v2/everything?q=%s&sources=al-jazeera-english&language=en&sortBy=publishedAt"),
            ]:
                try:
                    url = source_url % keyword.replace(" ", "+")
                    resp = requests.get(url, timeout=15)
                    
                    if resp.status_code == 200:
                        articles = resp.json().get("articles", [])[:max_per_keyword]
                        
                        for article in articles:
                            title = article.get("title", "")
                            
                            if not is_valid_language(title):
                                continue
                            
                            content = article.get("description", "") or article.get("content", "")
                            img_url = article.get("urlToImage", "")
                            local_img = download_image(img_url, f"{source_name.lower()}") if img_url else ""
                            
                            results.append({
                                "id": "",
                                "label": "real",
                                "platform": source_name,
                                "author": article.get("author", source_name),
                                "title": title[:200],
                                "content": content[:500],
                                "date": article.get("publishedAt", datetime.now().isoformat()),
                                "url": article.get("url", ""),
                                "likes": "0",
                                "comments": "0",
                                "shares": "0",
                                "subreddit": "",
                                "image_url": img_url,
                                "local_image_path": local_img,
                            })
                            
                            print(f"    ✓ {source_name}: {title[:60]}...")
                
                except Exception as e:
                    continue
    
    except Exception as e:
        print(f"  ✗ Mainstream scraper failed: {e}")
    
    return results


def print_banner():
    """Print welcome banner."""
    print("""
╔════════════════════════════════════════════════════════════╗
║   MULTI-SOURCE LABELED DATA GENERATOR FOR AI TRAINING      ║
║   Real Posts from: Reddit, BBC, Reuters, AlJazeera, etc    ║
║   Languages: English 🇬🇧 + Tiếng Việt 🇻🇳                   ║
║   Auto-rotating Keywords + Multiple Platforms              ║
╚════════════════════════════════════════════════════════════╝
    """)


def verify_environment():
    """Verify required dependencies."""
    print("[1/5] Verifying environment...\n")
    
    errors = []
    
    # Check Playwright
    try:
        from playwright.sync_api import sync_playwright
        print("  ✓ Playwright installed (for social media scraping)")
    except ImportError:
        print("  ⚠ Playwright not installed - will skip social media scraping")
    
    # Check Google GenAI
    try:
        from google import genai
        print("  ✓ Google GenAI SDK installed")
    except ImportError:
        errors.append("Google GenAI not installed. Run: pip install google-genai")
    
    # Check langdetect
    try:
        import langdetect
        print("  ✓ langdetect installed (for language filtering)")
    except ImportError:
        print("  ⚠ langdetect not installed - will skip language filtering: pip install langdetect")
    
    # Check config
    try:
        import config
        if config.GEMINI_API_KEY:
            print(f"  ✓ Gemini API key configured")
        else:
            errors.append("GEMINI_API_KEY is not set in config.py")
    except ImportError:
        errors.append("config.py not found")
    
    # Check PIL
    try:
        from PIL import Image
        print("  ✓ PIL (Pillow) installed - can save images")
    except ImportError:
        print("  ⚠ PIL not installed - will use minimal fallback")
    
    if errors:
        print("\n  ✗ ERRORS:")
        for err in errors:
            print(f"    - {err}")
        return False
    
    print("  All critical dependencies OK!\n")
    return True


def run_continuous_multi_source_scraper(target_count=50, rounds=3):
    """
    Scrape from multiple sources with continuous keyword rotation.
    - Round 1: Reddit (keyword set 1)
    - Round 2: News APIs (keyword set 2)  
    - Round 3: Mainstream (keyword set 3)
    """
    
    all_real_data = []
    
    print(f"[2/5] Scraping REAL data from multiple sources ({rounds} rounds)...\n")
    
    per_round = max(target_count // rounds, 1)
    keywords_en_per_round = KEYWORDS_EN[::max(len(KEYWORDS_EN)//rounds, 1)]
    keywords_vi_per_round = KEYWORDS_VI[::max(len(KEYWORDS_VI)//rounds, 1)]
    
    # Round 1: Reddit
    print(f"  ROUND 1: Reddit (rotating keywords)")
    reddit_data = scrape_reddit(keywords_en_per_round + keywords_vi_per_round, max_per_keyword=3)
    all_real_data.extend(reddit_data[:per_round])
    print(f"    Collected: {len(reddit_data[:per_round])} posts\n")
    time.sleep(2)
    
    # Round 2: News APIs
    print(f"  ROUND 2: News APIs (BBC, Reuters, AlJazeera)")
    news_data = scrape_bbc_reuters(keywords_en_per_round, max_per_keyword=3)
    all_real_data.extend(news_data[:per_round])
    print(f"    Collected: {len(news_data[:per_round])} posts\n")
    time.sleep(2)
    
    # Round 3: Alternative sources
    if len(all_real_data) < target_count:
        print(f"  ROUND 3: Additional sources (if needed)")
        additional_data = scrape_reddit(keywords_vi_per_round, max_per_keyword=2)
        all_real_data.extend(additional_data[:max(target_count - len(all_real_data), 0)])
        print(f"    Collected: {len(additional_data)} posts\n")
    
    # Keep only target count
    all_real_data = all_real_data[:target_count]
    
    print(f"  ✓ Total collected: {len(all_real_data)} real posts\n")
    return all_real_data


def run_fake_generator(target_count=50, use_imagen=False):
    """Generate fake data using Gemini AI."""
    print(f"[3/5] Generating FAKE data with AI (EN + VI)...\n")
    try:
        from fake_data_generator import generate_fake_data
        fake_data = generate_fake_data(count=target_count, use_imagen=use_imagen)
        
        # Language check
        valid_fake_data = []
        for entry in fake_data:
            title = entry.get("title", "")
            if is_valid_language(title):
                valid_fake_data.append(entry)
        
        print(f"  ✓ Generated {len(valid_fake_data)}/{len(fake_data)} fake posts (EN/VI filtered)\n")
        return valid_fake_data
    except Exception as e:
        print(f"  ✗ Generator error: {e}\n")
        return []


def merge_and_save(real_data, fake_data, filename="labeled_dataset_realworld.csv"):
    """Merge real and fake data, shuffle, and save to CSV with language tags."""
    
    print(f"[4/5] Merging and saving to CSV...\n")
    
    filepath = os.path.join(OUTPUT_DIR, filename)
    
    # Combine all data
    all_data = real_data + fake_data
    
    # Add language metadata
    for entry in all_data:
        title = entry.get("title", "")
        if HAS_LANGDETECT:
            try:
                lang = detect(title)
                entry["language"] = "English" if lang == "en" else "Vietnamese" if lang == "vi" else "Other"
            except:
                entry["language"] = "Unknown"
        else:
            # Simple fallback language detection
            title_lower = title.lower()
            if any(vi_kw in title_lower for vi_kw in ["của", "và", "là", "tại", "để"]):
                entry["language"] = "Vietnamese"
            else:
                entry["language"] = "English"  # Default to English
    
    # Shuffle to mix real and fake
    random.shuffle(all_data)
    
    # Re-assign sequential IDs
    for i, row in enumerate(all_data, 1):
        row["id"] = f"entry_{i:04d}"
    
    # Define CSV columns (including language and platform)
    fieldnames = [
        "id", "label", "platform", "author", "title", "content",
        "language", "date", "url", "likes", "comments", "shares",
        "subreddit", "image_url", "local_image_path"
    ]
    
    # Write to CSV
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        
        for row in all_data:
            # Ensure all fields exist
            for field in fieldnames:
                if field not in row:
                    row[field] = ""
            writer.writerow(row)
    
    print(f"  ✓ Saved to {filename}")
    print(f"  📁 Location: {filepath}\n")
    return filepath, all_data


def print_summary(all_data, filepath):
    """Print dataset summary with platform and language breakdown."""
    
    total = len(all_data)
    real_count = sum(1 for d in all_data if d.get("label") == "real")
    fake_count = sum(1 for d in all_data if d.get("label") == "fake")
    
    # Platform breakdown
    platforms = {}
    for d in all_data:
        p = d.get("platform", "Unknown")
        platforms[p] = platforms.get(p, 0) + 1
    
    # Language breakdown
    en_count = sum(1 for d in all_data if d.get("language") == "English")
    vi_count = sum(1 for d in all_data if d.get("language") == "Vietnamese")
    
    with_images = sum(1 for d in all_data if d.get("local_image_path", ""))
    
    platform_str = "  ".join([f"{p}: {c}" for p, c in sorted(platforms.items())])
    
    print(f"""
╔════════════════════════════════════════════════════════════╗
║           MULTI-SOURCE DATASET GENERATION COMPLETE!        ║
╠════════════════════════════════════════════════════════════╣
║  Total entries:              {total:>5}                          ║
║  Real posts (labeled):       {real_count:>5} ({100*real_count//total if total else 0:>3}%)                    ║
║  Fake posts (labeled):       {fake_count:>5} ({100*fake_count//total if total else 0:>3}%)                    ║
║                                                              ║
║  Language breakdown:                                        ║
║    English:                  {en_count:>5}                          ║
║    Vietnamese:               {vi_count:>5}                          ║
║                                                              ║
║  Platform breakdown:                                        ║
║    {platform_str:<52} ║
║                                                              ║
║  Posts with images:          {with_images:>5}                          ║
║                                                              ║
║  CSV file: {os.path.basename(filepath):<45} ║
║  Images folder: labeled_data_generator/images/             ║
╚════════════════════════════════════════════════════════════╝
    """)


def main():
    """Main execution with multi-source scraping."""
    print_banner()
    
    TOTAL_TARGET = 50      # Total entries
    REAL_TARGET = 25       # Real posts from multiple sources
    FAKE_TARGET = 25       # Fake posts from AI
    SCRAPING_ROUNDS = 3    # Number of scraping rounds with keyword rotation
    
    # Step 1: Verify environment
    if not verify_environment():
        print("✗ Failed to meet requirements. Exiting.")
        return
    
    # Step 2: Scrape real data from multiple sources with keyword rotation
    real_data = run_continuous_multi_source_scraper(REAL_TARGET, rounds=SCRAPING_ROUNDS)
    
    # Step 3: Generate fake data with language filtering
    fake_data = run_fake_generator(FAKE_TARGET, use_imagen=False)
    
    # Step 4: Merge and save
    filepath, all_data = merge_and_save(real_data, fake_data)
    
    # Step 5: Print summary
    print_summary(all_data, filepath)
    
    print("""
✓ Dataset ready for AI training!
  
  Features:
  - Real posts from: Reddit, BBC, Reuters, AlJazeera
  - Auto-rotating keywords (continuous scraping)
  - Languages: English 🇬🇧 + Vietnamese 🇻🇳
  - Mixed real & fake for supervised learning
  - Local images for efficient loading
  - Platform diversity for robust detection
    """)


if __name__ == "__main__":
    main()
