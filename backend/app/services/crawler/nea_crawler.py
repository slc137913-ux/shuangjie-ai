"""NEA (国家能源局) web scraper."""

import hashlib
from datetime import date, datetime

import httpx
from bs4 import BeautifulSoup


class NEACrawler:
    """Crawler for the National Energy Administration website."""

    BASE_URL = "https://www.nea.gov.cn"
    # Policy/notice section
    POLICY_LIST_URL = "https://www.nea.gov.cn/nyjgh/index.htm"
    # RSS feed
    RSS_URL = "https://www.nea.gov.cn/sjzz/index.xml"

    def __init__(self):
        self.issuing_body = "国家能源局"

    async def fetch_latest(self, max_items: int = 20) -> list[dict]:
        """Fetch latest policy announcements from NEA."""
        # Try RSS first
        try:
            from app.services.crawler.rss_crawler import RssCrawler
            rss = RssCrawler(self.RSS_URL, self.issuing_body)
            items = await rss.fetch_feed()
            if items:
                return items[:max_items]
        except Exception:
            pass

        # Fallback to HTML scraping
        return await self._scrape_list_page(max_items)

    async def _scrape_list_page(self, max_items: int) -> list[dict]:
        """Scrape the policy list page."""
        async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
            resp = await client.get(
                self.POLICY_LIST_URL,
                headers={
                    "User-Agent": (
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/120.0.0.0 Safari/537.36"
                    ),
                },
            )
            resp.raise_for_status()
            return self._parse_list(resp.text, max_items)

    def _parse_list(self, html: str, max_items: int) -> list[dict]:
        """Parse list page to extract policy items."""
        soup = BeautifulSoup(html, "lxml")
        items = []

        link_selectors = [
            "ul li a",
            ".list-item a",
            ".news-list a",
            "a[href*='content']",
        ]

        links = []
        for selector in link_selectors:
            found = soup.select(selector)
            if found:
                links = found
                break

        for link in links[:max_items]:
            href = link.get("href", "")
            title = link.get("title", "") or link.get_text(strip=True)

            if href and not href.startswith("http"):
                href = self.BASE_URL.rstrip("/") + "/" + href.lstrip("/")

            if not title or not href:
                continue

            # Filter for relevant policy content
            keywords = ["通知", "公告", "办法", "规定", "意见", "电力", "能源", "新能源", "规划"]
            if not any(kw in title for kw in keywords):
                continue

            items.append({
                "title": title.strip(),
                "issuing_body": self.issuing_body,
                "publish_date": date.today(),
                "content": title.strip(),
                "source_url": href,
                "raw_html_hash": hashlib.sha256(href.encode()).hexdigest(),
            })

        return items

    async def fetch_detail(self, url: str) -> str | None:
        """Fetch full content of a policy detail page."""
        async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
            try:
                resp = await client.get(url, headers={
                    "User-Agent": (
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36"
                    ),
                })
                resp.raise_for_status()
                return self._extract_content(resp.text)
            except Exception:
                return None

    def _extract_content(self, html: str) -> str:
        """Extract main content from detail page."""
        soup = BeautifulSoup(html, "lxml")
        for selector in [
            ".article-content",
            ".content",
            ".TRS_Editor",
            "#content",
            "article",
        ]:
            container = soup.select_one(selector)
            if container:
                return container.get_text(strip=True)
        return soup.get_text(strip=True)[:5000]
