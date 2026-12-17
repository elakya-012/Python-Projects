import json
import re
import requests
from bs4 import BeautifulSoup

URL = "https://books.toscrape.com/catalogue/page-1.html"
OUTPUT_FILE = "books.json"


def scrape_books(url):
    print(f"GET {url} ...", end=" ")
    response = requests.get(url, timeout=10)
    print(f"{response.status_code} {response.reason}")
    response.raise_for_status()

    print("Parsing HTML with BeautifulSoup...")
    soup = BeautifulSoup(response.text, "html.parser")
    book_cards = soup.select("article.product_pod")
    print(f"Found {len(book_cards)} books on page 1")

    books = []
    for card in book_cards:
        # 1. Title
        title = card.select_one("h3 a")["title"]

        # 2. Price (strip currency symbol and convert to float)
        raw_price = card.select_one("p.price_color").text.strip()
        price = float(re.sub(r"[^0-9.]", "", raw_price))

        # 3. Availability (True if "In stock")
        availability = card.select_one("p.instock.availability").text.strip()
        in_stock = "in stock" in availability.lower()

        books.append({
            "title": title,
            "price": price,
            "in_stock": in_stock,
        })

    return books


def save_to_json(data, filename):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"✓ Saved {len(data)} items to {filename}")


if __name__ == "__main__":
    scraped_books = scrape_books(URL)
    save_to_json(scraped_books, OUTPUT_FILE)

    print("\nSample output:")
    print(json.dumps(scraped_books[:2], indent=2, ensure_ascii=False))