from contextlib import asynccontextmanager

from fastapi import FastAPI

from .database import Base, engine
from .routers import stats, urls


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="URL Shortener API",
    description="A production-ready URL shortening service with click analytics.",
    version="1.0.0",
    lifespan=lifespan,
)

@app.get("/health", tags=["health"])
def health_check():
    return {"status": "ok"}


app.include_router(urls.router)
app.include_router(stats.router)
