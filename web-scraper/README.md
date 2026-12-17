# Python Web Scraper

A lightweight **Web Scraper** built with Python, `requests`, and `BeautifulSoup` that extracts book catalog data from [Books to Scrape](https://books.toscrape.com/) and saves it as clean, structured JSON.

## Features

- **HTTP Fetching:** Sends GET requests to the target catalog page with status code verification (`200 OK`).
- **HTML Parsing:** Uses `BeautifulSoup` and CSS selectors to extract book titles, prices, and stock availability.
- **Data Cleaning:** Strips currency symbols using regular expressions (`re.sub`) and converts prices to numeric `float` values.
- **JSON Output:** Saves the scraped records locally to `books.json` with UTF-8 encoding and clean indentation.

## Tech Stack

- **Python**
- **Requests** (HTTP client)
- **BeautifulSoup4** (HTML parsing)
- **Regex (`re`) & JSON (`json`)** (Standard library)

## Project Structure

```text
web-scraper/
├── scraper.py     # Main script to fetch, parse, and save book data
├── books.json     # Scraped output (title, price, in_stock)
├── .gitignore     # Ignores venv/, __pycache__/, and .env
└── README.md