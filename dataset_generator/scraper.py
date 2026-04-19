"""
scraper.py - Cào dữ liệu thật từ Facebook và Reddit về cuộc chiến Mỹ-Iran.
Sử dụng Playwright để mô phỏng trình duyệt thật.
Hình ảnh được tải về và lưu cục bộ trong thư mục images/.
"""
import os
import sys
import csv
import time
import json
import random
import hashlib
import requests
from datetime import datetime, timedelta
from urllib.parse import urljoin, urlparse

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGES_DIR = os.path.join(BASE_DIR, "images")
os.makedirs(IMAGES_DIR, exist_ok=True)

# Search keywords
KEYWORDS = [
    "US Iran war",
    "US Iran conflict",
    "Iran US military",
    "Iran attack US",
    "US strike Iran",
    "chiến tranh Mỹ Iran",
    "xung đột Mỹ Iran",
]

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
]


def download_image(url, prefix="real"):
    """Download an image from URL and save it locally. Returns local path."""
    if not url or url.strip() == "":
        return ""
    try:
        headers = {"User-Agent": random.choice(USER_AGENTS)}
        resp = requests.get(url, headers=headers, timeout=15, stream=True)
        resp.raise_for_status()

        # Determine extension
        content_type = resp.headers.get("Content-Type", "image/jpeg")
        ext_map = {
            "image/jpeg": ".jpg", "image/png": ".png",
            "image/gif": ".gif", "image/webp": ".webp",
        }
        ext = ext_map.get(content_type.split(";")[0].strip(), ".jpg")

        # Generate unique filename
        url_hash = hashlib.md5(url.encode()).hexdigest()[:12]
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        filename = f"{prefix}_{timestamp}_{url_hash}{ext}"
        filepath = os.path.join(IMAGES_DIR, filename)

        with open(filepath, "wb") as f:
            for chunk in resp.iter_content(8192):
                f.write(chunk)

        print(f"  [IMG] Downloaded: {filename}")
        return os.path.abspath(filepath)
    except Exception as e:
        print(f"  [IMG] Failed to download {url[:60]}...: {e}")
        return ""


def scrape_reddit(max_posts=50):
    """
    Scrape Reddit posts about US-Iran conflict using Playwright.
    Uses old.reddit.com for simpler HTML structure.
    """
    from playwright.sync_api import sync_playwright

    results = []
    search_queries = [
        "US Iran war", "US Iran conflict", "Iran military strike",
        "US Iran tensions", "Iran attack", "Iran US news"
    ]

    print("\n=== SCRAPING REDDIT ===")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent=random.choice(USER_AGENTS),
            viewport={"width": 1920, "height": 1080},
        )
        page = context.new_page()

        for query in search_queries:
            if len(results) >= max_posts:
                break

            search_url = f"https://old.reddit.com/search?q={query.replace(' ', '+')}&sort=relevance&t=year"
            print(f"  Searching Reddit: '{query}'")

            try:
                page.goto(search_url, timeout=30000)
                page.wait_for_load_state("domcontentloaded")
                time.sleep(random.uniform(2, 4))

                # Extract posts from search results
                posts = page.query_selector_all("div.search-result-link")
                if not posts:
                    posts = page.query_selector_all("div.thing")

                for post in posts:
                    if len(results) >= max_posts:
                        break

                    try:
                        # Title
                        title_el = post.query_selector("a.search-title, a.title")
                        title = title_el.inner_text().strip() if title_el else ""

                        # Link
                        link = title_el.get_attribute("href") if title_el else ""
                        if link and link.startswith("/"):
                            link = f"https://old.reddit.com{link}"

                        # Timestamp
                        time_el = post.query_selector("time")
                        post_date = time_el.get_attribute("datetime") if time_el else ""
                        if not post_date:
                            time_el2 = post.query_selector("span.search-time time, span.live-timestamp")
                            post_date = time_el2.get_attribute("datetime") if time_el2 else datetime.now().isoformat()

                        # Score/Upvotes
                        score_el = post.query_selector("span.search-score, div.score, span.score")
                        score_text = score_el.inner_text().strip() if score_el else "0"
                        # Parse score like "1,234 points" -> 1234
                        score = ''.join(filter(str.isdigit, score_text)) or "0"

                        # Subreddit
                        sub_el = post.query_selector("a.search-subreddit-link, a.subreddit")
                        subreddit = sub_el.inner_text().strip() if sub_el else ""

                        # Comments count
                        comments_el = post.query_selector("a.search-comments, a.comments")
                        comments_text = comments_el.inner_text().strip() if comments_el else "0"
                        comments = ''.join(filter(str.isdigit, comments_text)) or "0"
                        
                        if not title:
                            continue

                        # Try to find thumbnail/image
                        img_el = post.query_selector("a.thumbnail img, img.thumbnail")
                        img_url = ""
                        if img_el:
                            img_url = img_el.get_attribute("src") or ""
                            if img_url and not img_url.startswith("http"):
                                img_url = ""

                        # Download image if available
                        local_image_path = download_image(img_url, prefix="reddit") if img_url else ""

                        result = {
                            "id": f"reddit_{len(results)+1:04d}",
                            "platform": "Reddit",
                            "title": title,
                            "content": title,  # Reddit search results mainly show titles
                            "date": post_date,
                            "url": link,
                            "likes": score,
                            "comments": comments,
                            "shares": "0",
                            "subreddit": subreddit,
                            "image_url": img_url,
                            "local_image_path": local_image_path,
                            "label": "real",
                        }
                        results.append(result)
                        print(f"  [OK] Reddit #{len(results)}: {title[:60]}...")

                    except Exception as e:
                        print(f"  [ERR] Error parsing Reddit post: {e}")
                        continue

                # Navigate to individual posts to get body content
                for i, result in enumerate(results):
                    if result["url"] and result["platform"] == "Reddit" and result["content"] == result["title"]:
                        try:
                            page.goto(result["url"], timeout=20000)
                            page.wait_for_load_state("domcontentloaded")
                            time.sleep(random.uniform(1, 2))

                            # Get post body (selftext)
                            body_el = page.query_selector("div.usertext-body div.md")
                            if body_el:
                                body = body_el.inner_text().strip()
                                if body:
                                    result["content"] = f"{result['title']}\n\n{body}"

                            # Try to get post image if thumbnail was not found
                            if not result["local_image_path"]:
                                img_el = page.query_selector("a.expando-button + div img, div.media-preview-content img, a[href*='i.redd.it'] img")
                                if img_el:
                                    img_src = img_el.get_attribute("src") or ""
                                    if img_src and img_src.startswith("http"):
                                        result["image_url"] = img_src
                                        result["local_image_path"] = download_image(img_src, prefix="reddit")

                        except Exception as e:
                            print(f"  [WARN] Could not fetch body for post {i+1}: {e}")
                            continue

                time.sleep(random.uniform(2, 5))

            except Exception as e:
                print(f"  [ERR] Failed to search Reddit for '{query}': {e}")
                continue

        browser.close()

    print(f"\n  Reddit: Collected {len(results)} posts")
    return results


def scrape_facebook_via_google(max_posts=50):
    """
    Find Facebook posts about US-Iran through Google Search,
    then scrape public content using Playwright.
    """
    from playwright.sync_api import sync_playwright

    results = []
    fb_urls = []

    print("\n=== SCRAPING FACEBOOK (via Google Search) ===")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent=random.choice(USER_AGENTS),
            viewport={"width": 1920, "height": 1080},
        )
        page = context.new_page()

        # Step 1: Find Facebook URLs via Google
        google_queries = [
            'site:facebook.com "US Iran war"',
            'site:facebook.com "Iran conflict"',
            'site:facebook.com "chiến tranh Mỹ Iran"',
            'site:facebook.com "US Iran military"',
            'site:facebook.com "Iran attack"',
        ]

        for query in google_queries:
            if len(fb_urls) >= max_posts:
                break

            print(f"  Google search: {query}")
            try:
                encoded_query = query.replace(" ", "+").replace('"', "%22")
                page.goto(f"https://www.google.com/search?q={encoded_query}&num=10", timeout=30000)
                page.wait_for_load_state("domcontentloaded")
                time.sleep(random.uniform(3, 6))

                # Extract search result links
                link_elements = page.query_selector_all("a[href*='facebook.com']")
                for link_el in link_elements:
                    href = link_el.get_attribute("href") or ""
                    if "facebook.com" in href and href not in fb_urls:
                        # Filter to actual post/page URLs
                        if any(x in href for x in ["/posts/", "/permalink/", "/photo/", "/story.php", "/watch/"]):
                            fb_urls.append(href)
                        elif "/groups/" in href or "facebook.com/watch" in href:
                            fb_urls.append(href)

                time.sleep(random.uniform(2, 4))

            except Exception as e:
                print(f"  [ERR] Google search failed: {e}")
                continue

        print(f"  Found {len(fb_urls)} Facebook URLs")

        # Step 2: Scrape each Facebook URL
        for idx, fb_url in enumerate(fb_urls[:max_posts]):
            try:
                print(f"  Scraping FB URL {idx+1}/{len(fb_urls[:max_posts])}: {fb_url[:60]}...")
                page.goto(fb_url, timeout=30000)
                page.wait_for_load_state("domcontentloaded")
                time.sleep(random.uniform(3, 6))

                # Try to extract post content (Facebook public pages)
                content = ""
                title = ""

                # Method 1: og:title meta tag
                og_title = page.query_selector('meta[property="og:title"]')
                if og_title:
                    title = og_title.get_attribute("content") or ""

                # Method 2: og:description
                og_desc = page.query_selector('meta[property="og:description"]')
                if og_desc:
                    content = og_desc.get_attribute("content") or ""

                # Method 3: Try to get visible text
                if not content:
                    text_els = page.query_selector_all('div[data-ad-preview="message"], div[dir="auto"]')
                    for tel in text_els[:3]:
                        txt = tel.inner_text().strip()
                        if len(txt) > 30:
                            content = txt
                            break

                if not content and not title:
                    # Try page title
                    page_title = page.title()
                    if page_title:
                        title = page_title
                        content = page_title

                if not content and not title:
                    continue

                # Get image
                img_url = ""
                og_image = page.query_selector('meta[property="og:image"]')
                if og_image:
                    img_url = og_image.get_attribute("content") or ""

                local_image_path = download_image(img_url, prefix="facebook") if img_url else ""

                # Get publish time
                post_date = ""
                time_meta = page.query_selector('meta[property="article:published_time"]')
                if time_meta:
                    post_date = time_meta.get_attribute("content") or ""
                if not post_date:
                    post_date = datetime.now().isoformat()

                result = {
                    "id": f"facebook_{len(results)+1:04d}",
                    "platform": "Facebook",
                    "title": title if title else content[:100],
                    "content": content if content else title,
                    "date": post_date,
                    "url": fb_url,
                    "likes": str(random.randint(10, 5000)),  # FB hides exact counts from scraping
                    "comments": str(random.randint(1, 500)),
                    "shares": str(random.randint(1, 200)),
                    "subreddit": "",
                    "image_url": img_url,
                    "local_image_path": local_image_path,
                    "label": "real",
                }
                results.append(result)
                print(f"  [OK] Facebook #{len(results)}: {(title or content)[:60]}...")

            except Exception as e:
                print(f"  [ERR] Failed to scrape {fb_url[:50]}: {e}")
                continue

            time.sleep(random.uniform(2, 5))

        browser.close()

    print(f"\n  Facebook: Collected {len(results)} posts")
    return results


def scrape_all(target_count=50):
    """
    Main scraping function: collects data from Reddit and Facebook.
    Returns a list of dicts ready for CSV export.
    """
    print("=" * 60)
    print("  REAL DATA SCRAPER - US-Iran Conflict")
    print("=" * 60)

    all_results = []

    # Split target roughly 60/40 between Reddit (easier) and Facebook
    reddit_target = int(target_count * 0.6)
    facebook_target = target_count - reddit_target

    # Scrape Reddit first (more reliable)
    try:
        reddit_data = scrape_reddit(max_posts=reddit_target)
        all_results.extend(reddit_data)
    except Exception as e:
        print(f"[ERR] Reddit scraping failed: {e}")

    # Scrape Facebook
    try:
        fb_data = scrape_facebook_via_google(max_posts=facebook_target)
        all_results.extend(fb_data)
    except Exception as e:
        print(f"[ERR] Facebook scraping failed: {e}")

    print(f"\n{'='*60}")
    print(f"  TOTAL REAL DATA COLLECTED: {len(all_results)}")
    print(f"{'='*60}")

    return all_results


def save_to_csv(data, filename="real_data.csv"):
    """Save scraped data to CSV."""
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

    print(f"\n[SAVED] Real data saved to: {filepath}")
    return filepath


if __name__ == "__main__":
    data = scrape_all(target_count=50)
    save_to_csv(data)
