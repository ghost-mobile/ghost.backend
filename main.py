from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import time
import os
import logging
from app.core.config import settings
from app.core.database import init_database, close_database
from app.core.middleware import (
    SecurityHeadersMiddleware,
    LoggingMiddleware,
    ExceptionHandlerMiddleware,
    RateLimitMiddleware
)
from app.routers import users, posts, comments, media, auth

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting GHOST API...")
    await init_database()
    logger.info("🚀 Database connected and tables created!")
    logger.info(f"🌐 Server accessible on: http://{settings.HOST}:{settings.PORT}")
    yield
    # Shutdown
    logger.info("Shutting down GHOST API...")
    await close_database()
    logger.info("📦 Database connection closed!")


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description=settings.APP_DESCRIPTION,
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
)

# Add security middleware
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(ExceptionHandlerMiddleware)
app.add_middleware(LoggingMiddleware)

# Add rate limiting in production
if not settings.DEBUG:
    app.add_middleware(RateLimitMiddleware, calls=100, period=60)

# Middleware pour accepter tous les hosts (tests massifs)
app.add_middleware(
    TrustedHostMiddleware, 
    allowed_hosts=["*"]  # Accepte tous les hosts
)

# CORS Configuration - OUVERT POUR TOUS (Tests massifs + Production mondiale)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Accepte TOUTES les origines
    allow_credentials=True,
    allow_methods=["*"],  # Toutes les méthodes HTTP
    allow_headers=["*"],  # Tous les headers
    allow_origin_regex=r".*",  # Regex pour accepter tout
)

# Include routers
app.include_router(auth.router, prefix="/api")
app.include_router(users.router, prefix="/api")
app.include_router(posts.router, prefix="/api")
app.include_router(comments.router, prefix="/api")
app.include_router(media.router, prefix="/api")

# Servir les fichiers statiques
uploads_dir = "uploads"
if not os.path.exists(uploads_dir):
    os.makedirs(uploads_dir)
app.mount("/uploads", StaticFiles(directory=uploads_dir), name="uploads")


@app.get("/")
async def root():
    """Point d'entrée de l'API"""
    return {
        "message": "👻 GHOST API - Réseau social anonyme local",
        "version": settings.APP_VERSION,
        "status": "active",
        "docs": "/docs" if settings.DEBUG else None
    }


@app.get("/health")
async def health_check():
    """Vérification de l'état de l'API"""
    from app.core.database import check_database_health
    
    db_healthy = await check_database_health()
    
    return {
        "status": "healthy" if db_healthy else "unhealthy",
        "message": "GHOST API is running smoothly! 👻",
        "database": "connected" if db_healthy else "disconnected",
        "timestamp": time.time()
    }


@app.get("/api/health")
async def api_health_check():
    """Vérification de l'état de l'API sous /api"""
    return await health_check()


if __name__ == "__main__":
    import uvicorn
    import asyncio
    import sys
    
    # Configuration optimisée pour Windows
    if sys.platform == "win32":
        # Utiliser ProactorEventLoop pour Windows (meilleure compatibilité)
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info",
        # Configuration optimisée pour Windows
        loop="asyncio",
        ws_ping_interval=None,  # Désactiver les pings WebSocket
        ws_ping_timeout=None,   # Désactiver les timeouts WebSocket
        timeout_keep_alive=30,  # Timeout plus long
        limit_concurrency=100,  # Limiter la concurrence
        backlog=50             # Limiter la queue de connexions
    )