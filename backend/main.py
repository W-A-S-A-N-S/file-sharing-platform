from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import init_db
from app.routers import auth, files, permissions, shared_links


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize database
    print("[INFO] Starting application...")
    await init_db()
    print("[INFO] Database initialized")
    yield
    # Shutdown
    print("[INFO] Shutting down...")


app = FastAPI(
    title="File Sharing API",
    description="File sharing and collaboration platform",
    version="1.0.0",
    lifespan=lifespan
)

# CORS settings
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed domains
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(files.router)
app.include_router(permissions.router)
app.include_router(shared_links.router)


@app.get("/")
async def root():
    return {
        "message": "File Sharing API",
        "docs": "/docs",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
