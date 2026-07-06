"""HTML text cleaning utilities."""

import re
from bs4 import BeautifulSoup


def clean_html(html: str) -> str:
    """Extract clean text from HTML, removing scripts, styles, and extra whitespace."""
    soup = BeautifulSoup(html, "lxml")

    # Remove script and style tags
    for tag in soup(["script", "style", "meta", "noscript"]):
        tag.decompose()

    text = soup.get_text(separator="\n")

    # Clean up whitespace
    text = re.sub(r"\n\s*\n", "\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = text.strip()

    return text


def extract_gov_policy_metadata(html: str) -> dict:
    """Extract metadata (title, date, document number) from Chinese government policy HTML."""
    soup = BeautifulSoup(html, "lxml")
    text = soup.get_text()

    metadata = {}

    # Try to find document number (发文编号)
    doc_patterns = [
        r"(发改[^。]*?〔\d{4〕\d+号)",
        r"(国能[^。]*?〔\d{4〕\d+号)",
        r"(〔\d{4〕\d+号)",
    ]
    for pattern in doc_patterns:
        match = re.search(pattern, text)
        if match:
            metadata["document_number"] = match.group(1)
            break

    # Try to find publish date
    date_patterns = [
        r"(\d{4}年\d{1,2}月\d{1,2}日)",
    ]
    for pattern in date_patterns:
        match = re.search(pattern, text)
        if match:
            metadata["publish_date_text"] = match.group(1)
            break

    return metadata
