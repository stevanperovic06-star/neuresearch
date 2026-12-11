import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .db import init_db
from .scheduler import start_scheduler
from .routers import diseases, studies, articles, stats, admin, recommendations, public

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    sched = start_scheduler() if settings.ENABLE_SCHEDULER else None
    try:
        yield
    finally:
        if sched:
            sched.shutdown(wait=False)


app = FastAPI(
    title="NeuReSearch API",
    description="Svako neurološko istraživanje, na jednom mjestu.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_origin_regex=r"https://neuresearch.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"app": "NeuReSearch API", "docs": "/docs"}


@app.get("/api/health")
def health():
    """Za UptimeRobot: namjerno ne dira bazu, da Neon može da spava."""
    return {"ok": True}


app.include_router(diseases.router)
app.include_router(studies.router)
app.include_router(articles.router)
app.include_router(stats.router)
app.include_router(admin.router)
app.include_router(recommendations.router)
app.include_router(public.router)
