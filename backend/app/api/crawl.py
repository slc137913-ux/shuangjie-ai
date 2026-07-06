"""Crawl management API endpoints."""

from datetime import datetime
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/api/v1/crawl", tags=["数据采集"])


class CrawlStatus(BaseModel):
    source: str
    last_run: str | None = None
    status: str = "idle"
    items_found: int = 0


class CrawlHistoryItem(BaseModel):
    source: str
    started_at: str
    finished_at: str | None = None
    status: str
    items_found: int
    error: str | None = None


# In-memory crawl status (will be replaced with DB persistence in Phase 4)
_crawl_status: dict[str, CrawlStatus] = {
    "ndrc": CrawlStatus(source="ndrc", last_run=None, status="idle"),
    "nea": CrawlStatus(source="nea", last_run=None, status="idle"),
}


@router.post("/trigger/{source}")
async def trigger_crawl(source: str):
    """Trigger a crawl for a specific source.
    Full implementation in Phase 4 — currently returns placeholder.
    """
    if source not in ("ndrc", "nea", "all"):
        raise HTTPException(status_code=400, detail="数据源必须为 'ndrc', 'nea', 或 'all'")

    sources = ["ndrc", "nea"] if source == "all" else [source]
    for s in sources:
        _crawl_status[s] = CrawlStatus(
            source=s,
            last_run=datetime.now().isoformat(),
            status="pending",
        )

    return {
        "status": "triggered",
        "sources": sources,
        "message": f"已触发 {', '.join(sources)} 采集任务",
    }


@router.get("/status")
async def get_crawl_status():
    return {"sources": list(_crawl_status.values())}
