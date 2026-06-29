# backend/main.py

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.routes import router
from backend.auth.routes import router as auth_router
from backend.db.mongo_client import ensure_user_indexes

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Runs once when the server starts up
    await ensure_user_indexes()
    yield
    # (nothing needed on shutdown for this project)

app = FastAPI(
    title="MarketMind API",
    description="Multi-Agent Autonomous Investment & Trend Research System",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api/auth")
app.include_router(router, prefix="/api")

@app.get("/")
async def root():
    return {"status": "MarketMind API is running"}