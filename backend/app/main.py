from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.config import get_settings
from app.api import chat, metadata, sql


settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    print("Starting SQL Copilot Agent...")
    yield
    print("Shutting down SQL Copilot Agent...")


app = FastAPI(
    title="SQL Copilot Agent",
    description="智能 SQL 开发副驾驶后端服务",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS configuration for Chrome extension
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat.router, prefix="/api/chat", tags=["Chat"])
app.include_router(metadata.router, prefix="/api/metadata", tags=["Metadata"])
app.include_router(sql.router, prefix="/api/sql", tags=["SQL"])


@app.get("/")
async def root():
    return {"message": "SQL Copilot Agent API", "version": "0.1.0"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
