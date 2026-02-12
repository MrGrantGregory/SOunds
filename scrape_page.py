#!/usr/bin/env python3
"""Scrape a web page and export structured page data.

Usage:
  python scrape_page.py https://example.com --out page.json --html-out page.html
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass
class PageData:
    url: str
    final_url: str
    status_code: int
    title: str
    meta_description: str
    headings: dict[str, list[str]]
    links: list[dict[str, str]]
    images: list[dict[str, str]]
    tables: list[list[list[str]]]
    text: str


def _require_bs4() -> Any:
    try:
        from bs4 import BeautifulSoup  # type: ignore
    except ImportError as exc:
        raise SystemExit(
            "Missing dependency: beautifulsoup4. Install with: pip install beautifulsoup4"
        ) from exc
    return BeautifulSoup


def scrape(url: str, timeout: int = 20) -> tuple[PageData, str]:
    BeautifulSoup = _require_bs4()
    try:
        import requests  # type: ignore
    except ImportError as exc:
        raise SystemExit(
            "Missing dependency: requests. Install with: pip install requests"
        ) from exc

    response = requests.get(
        url,
        timeout=timeout,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (X11; Linux x86_64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        },
    )
    response.raise_for_status()

    raw_html = response.text
    soup = BeautifulSoup(raw_html, "html.parser")

    title = (soup.title.string or "").strip() if soup.title else ""

    meta = soup.find("meta", attrs={"name": "description"})
    if not meta:
        meta = soup.find("meta", attrs={"property": "og:description"})
    meta_description = (meta.get("content") or "").strip() if meta else ""

    headings: dict[str, list[str]] = {}
    for level in range(1, 7):
        tag = f"h{level}"
        headings[tag] = [h.get_text(" ", strip=True) for h in soup.find_all(tag)]

    links = []
    for anchor in soup.find_all("a"):
        href = (anchor.get("href") or "").strip()
        text = anchor.get_text(" ", strip=True)
        if href:
            links.append({"text": text, "href": href})

    images = []
    for image in soup.find_all("img"):
        src = (image.get("src") or "").strip()
        alt = (image.get("alt") or "").strip()
        if src:
            images.append({"src": src, "alt": alt})

    tables = []
    for table in soup.find_all("table"):
        table_data = []
        for row in table.find_all("tr"):
            cells = row.find_all(["th", "td"])
            table_data.append([cell.get_text(" ", strip=True) for cell in cells])
        if table_data:
            tables.append(table_data)

    for removable in soup(["script", "style", "noscript"]):
        removable.decompose()
    text = "\n".join(
        line.strip() for line in soup.get_text("\n").splitlines() if line.strip()
    )

    page_data = PageData(
        url=url,
        final_url=response.url,
        status_code=response.status_code,
        title=title,
        meta_description=meta_description,
        headings=headings,
        links=links,
        images=images,
        tables=tables,
        text=text,
    )
    return page_data, raw_html


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Scrape a webpage and export key page information as JSON and HTML."
    )
    parser.add_argument("url", help="Page URL to scrape")
    parser.add_argument(
        "--out",
        default="page_data.json",
        help="Output JSON file path (default: page_data.json)",
    )
    parser.add_argument(
        "--html-out",
        default="page_raw.html",
        help="Output raw HTML file path (default: page_raw.html)",
    )
    parser.add_argument(
        "--timeout", type=int, default=20, help="HTTP timeout in seconds (default: 20)"
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    data, raw_html = scrape(args.url, timeout=args.timeout)

    out = Path(args.out)
    html_out = Path(args.html_out)

    out.write_text(json.dumps(asdict(data), indent=2, ensure_ascii=False), encoding="utf-8")
    html_out.write_text(raw_html, encoding="utf-8")

    print(f"Saved scraped page data to: {out}")
    print(f"Saved raw HTML to: {html_out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
