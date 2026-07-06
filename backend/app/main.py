"""FastAPI application entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db, async_session_factory
from app.seed_data import seed_initial_data
from app.services.crawler.scheduler import start_scheduler, stop_scheduler
from app.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle: startup and shutdown."""
    # Startup
    print("[Startup] Initializing database...")
    await init_db()

    print("[Startup] Seeding initial data...")
    async with async_session_factory() as session:
        await seed_initial_data(session)
        await session.commit()

    print("[Startup] Starting background scheduler...")
    start_scheduler()

    yield

    # Shutdown
    print("[Shutdown] Stopping scheduler...")
    stop_scheduler()


app = FastAPI(
    title="双杰电气竞品分析AI助手",
    description="自动监测发改委/能源局政策，利用大模型进行语义匹配的竞品分析系统",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS for frontend dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
from app.api.policies import router as policies_router
from app.api.companies import router as companies_router
from app.api.products import router as products_router
from app.api.matches import router as matches_router
from app.api.analysis import router as analysis_router
from app.api.crawl import router as crawl_router

app.include_router(policies_router)
app.include_router(companies_router)
app.include_router(products_router)
app.include_router(matches_router)
app.include_router(analysis_router)
app.include_router(crawl_router)


@app.get("/")
async def root():
    return {
        "app": "双杰电气竞品分析AI助手",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get("/health")
async def health():
    return {"status": "ok"}
