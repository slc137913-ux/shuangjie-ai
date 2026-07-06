"""RSS feed crawler for government policy feeds."""

import hashlib
from datetime import datetime, date
from typing import Optional
from xml.etree import ElementTree

import httpx


class RssCrawler:
    """Base RSS crawler for policy feeds."""

    def __init__(self, feed_url: str, issuing_body: str):
        self.feed_url = feed_url
        self.issuing_body = issuing_body

    async def fetch_feed(self) -> list[dict]:
        """Fetch and parse RSS feed, return list of policy dicts."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(self.feed_url)
            resp.raise_for_status()
            return self._parse_xml(resp.text)

    def _parse_xml(self, xml_text: str) -> list[dict]:
        """Parse RSS XML into structured policy items."""
        items = []
        root = ElementTree.fromstring(xml_text)
        # Handle both RSS 2.0 and Atom feeds
        channel = root.find("channel")
        if channel is not None:
            # RSS 2.0
            for item_elem in channel.findall("item"):
                item = self._parse_rss_item(item_elem)
                if item:
                    items.append(item)
        else:
            # Atom
            for entry in root.findall("{http://www.w3.org/2005/Atom}entry"):
                item = self._parse_atom_entry(entry)
                if item:
                    items.append(item)
        return items

    def _parse_rss_item(self, item_elem) -> Optional[dict]:
        title = item_elem.findtext("title", "")
        link = item_elem.findtext("link", "")
        description = item_elem.findtext("description", "")
        pub_date_str = item_elem.findtext("pubDate", "")

        pub_date = self._parse_date_rss(pub_date_str) if pub_date_str else date.today()

        content = description
        raw_hash = hashlib.sha256(content.encode("utf-8")).hexdigest() if content else ""

        if not title or not link:
            return None

        return {
            "title": title.strip(),
            "issuing_body": self.issuing_body,
            "publish_date": pub_date,
            "content": content.strip(),
            "source_url": link.strip(),
            "raw_html_hash": raw_hash,
        }

    def _parse_atom_entry(self, entry) -> Optional[dict]:
        ns = "{http://www.w3.org/2005/Atom}"
        title = entry.findtext(f"{ns}title", "")
        link_elem = entry.find(f"{ns}link")
        link = link_elem.get("href", "") if link_elem is not None else ""
        content_elem = entry.find(f"{ns}content")
        content = content_elem.text if content_elem is not None else ""
        updated = entry.findtext(f"{ns}updated", "")

        pub_date = self._parse_date_atom(updated) if updated else date.today()

        raw_hash = hashlib.sha256(content.encode("utf-8")).hexdigest() if content else ""

        if not title or not link:
            return None

        return {
            "title": title.strip(),
            "issuing_body": self.issuing_body,
            "publish_date": pub_date,
            "content": content.strip(),
            "source_url": link.strip(),
            "raw_html_hash": raw_hash,
        }

    def _parse_date_rss(self, date_str: str) -> date:
        """Parse common RSS date formats."""
        from email.utils import parsedate_to_datetime
        try:
            return parsedate_to_datetime(date_str).date()
        except (ValueError, TypeError):
            return date.today()

    def _parse_date_atom(self, date_str: str) -> date:
        """Parse Atom date format."""
        try:
            return datetime.fromisoformat(date_str.replace("Z", "+00:00")).date()
        except (ValueError, TypeError):
            return date.today()
