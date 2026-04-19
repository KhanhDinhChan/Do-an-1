"""
test_scraper.py - Debug scraping issues
"""
import sys
import os
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 60)
print("TESTING REDDIT SCRAPER")
print("=" * 60)

try:
    from labeled_data_generator.real_data_scraper import scrape_reddit
    
    print("\n[1] Testing scrape_reddit()...\n")
    results = scrape_reddit(['US Iran conflict'], max_posts=3)
    
    print(f"\n✓ Results: {len(results)} posts collected")
    
    for i, r in enumerate(results[:3], 1):
        title = r.get("title", "No title")
        print(f"\n  Post {i}:")
        print(f"    Title: {title[:70]}...")
        print(f"    Platform: {r.get('platform')}")
        print(f"    Author: {r.get('author')}")

except Exception as e:
    print(f"\n✗ ERROR: {e}")
    print("\nFull traceback:")
    traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("DIAGNOSIS:")
    print("=" * 60)
    print("Possible reasons:")
    print("1. Playwright browser not installed - run: playwright install")
    print("2. Reddit blocking requests - try VPN or wait")
    print("3. Network timeout - check internet connection")
    print("4. Reddit changed HTML structure - need to update selectors")
    print("=" * 60)
