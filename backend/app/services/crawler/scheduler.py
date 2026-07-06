"""Scheduler for periodic policy crawling."""

from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.config import settings

scheduler = AsyncIOScheduler()
_crawl_jobs = {}


async def crawl_all_sources():
    """Crawl all configured policy sources."""
    from app.services.crawler.ndrc_crawler import NDRCCrawler
    from app.services.crawler.nea_crawler import NEACrawler

    ndrc = NDRCCrawler()
    nea = NEACrawler()

    results = {"ndrc": 0, "nea": 0}

    try:
        ndrc_items = await ndrc.fetch_latest()
        results["ndrc"] = len(ndrc_items)
        # TODO: Save to DB in Phase 6 integration
        print(f"[Crawler] NDRC: found {len(ndrc_items)} items")
    except Exception as e:
        print(f"[Crawler] NDRC error: {e}")

    try:
        nea_items = await nea.fetch_latest()
        results["nea"] = len(nea_items)
        print(f"[Crawler] NEA: found {len(nea_items)} items")
    except Exception as e:
        print(f"[Crawler] NEA error: {e}")

    return results


def start_scheduler():
    """Start the APScheduler with crawl jobs."""
    interval = settings.crawl_interval_hours

    scheduler.add_job(
        crawl_all_sources,
        "interval",
        hours=interval,
        id="crawl_policies",
        replace_existing=True,
        next_run_time=None,  # Don't run immediately on start
    )

    scheduler.start()
    print(f"[Scheduler] Crawl job scheduled every {interval}h (next run on trigger)")


def stop_scheduler():
    """Stop the scheduler."""
    if scheduler.running:
        scheduler.shutdown(wait=False)
