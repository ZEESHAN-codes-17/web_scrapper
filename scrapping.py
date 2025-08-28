# day17_web_scraper.py
"""
Day 17 Project: Web Scraper (Quotes)
------------------------------------
This script scrapes quotes, authors, and tags from https://quotes.toscrape.com/
and saves them into a CSV file.
"""

import csv
import time
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

BASE_URL = "https://quotes.toscrape.com/"
START_URL = BASE_URL

headers = {
    "User-Agent": "Mozilla/5.0 (compatible; Day17Scraper/1.0; +learning)"
}

def scrape_page(url):
    """Return list of dicts: [{text, author, tags}] for a single page."""
    resp = requests.get(url, headers=headers, timeout=10)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    rows = []
    for q in soup.select("div.quote"):
        text = q.select_one("span.text").get_text(strip=True)
        author = q.select_one("small.author").get_text(strip=True)
        tags = [t.get_text(strip=True) for t in q.select("div.tags a.tag")]
        rows.append({
            "text": text,
            "author": author,
            "tags": ", ".join(tags)
        })

    # Find next page link, if any
    next_a = soup.select_one("li.next > a")
    next_url = urljoin(BASE_URL, next_a["href"]) if next_a else None
    return rows, next_url

def main():
    all_rows = []
    url = START_URL
    page_no = 1

    while url:
        print(f"Scraping page {page_no}: {url}")
        try:
            rows, url = scrape_page(url)
            all_rows.extend(rows)
        except requests.RequestException as e:
            print(f"Request failed on page {page_no}: {e}")
            break

        page_no += 1
        time.sleep(1)  # polite delay

    # Save to CSV
    out_file = "quotes.csv"
    with open(out_file, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["text", "author", "tags"])
        writer.writeheader()
        writer.writerows(all_rows)

    print(f"✅ Done. Saved {len(all_rows)} quotes to {out_file}")

if __name__ == "__main__":
    main()
