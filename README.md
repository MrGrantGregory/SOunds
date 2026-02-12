## Website Scraper

This repo includes a simple script to scrape a webpage and save both structured data and raw HTML.

### What it captures
- HTTP status code and final URL (after redirects)
- Page title
- Meta description
- Headings (`h1` to `h6`)
- All links (text + `href`)
- All images (`src` + `alt`)
- Table contents
- Main visible text (with script/style removed)
- Full raw HTML of the fetched page

### Setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Usage
```bash
python scrape_page.py "https://example.com" --out example.json --html-out example.html
```

If `--html-out` is not provided, raw HTML is saved to `page_raw.html`.
