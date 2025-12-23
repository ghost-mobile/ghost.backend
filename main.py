from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import time
import os
from app.core.config import settings
from app.core.database import init_database, close_database
from app.routers import users, posts, comments, media


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await init_database()
    print("🚀 Database connected and tables created!")
    print(f"🌐 Server accessible on: http://{settings.HOST}:{settings.PORT}")
    yield
    # Shutdown
    await close_database()
    print("📦 Database connection closed!")


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description=settings.APP_DESCRIPTION,
    version=settings.APP_VERSION,
    lifespan=lifespan
)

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

# Middleware pour ajouter des headers de performance
@app.middleware("http")
async def add_performance_headers(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    
    # Headers pour optimiser les performances
    response.headers["X-Process-Time"] = str(process_time)
    response.headers["X-Server-Name"] = "GHOST-API"
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "*"
    
    return response

# Include routers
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
        "version": "1.0.0",
        "status": "active",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Vérification de l'état de l'API"""
    return {
        "status": "healthy",
        "message": "GHOST API is running smoothly! 👻"
    }


@app.get("/api/health")
async def api_health_check():
    """Vérification de l'état de l'API sous /api"""
    return {
        "status": "healthy",
        "message": "GHOST API is running smoothly! 👻",
        "timestamp": time.time()
    }


@app.get("/post/{post_id}")
async def get_shared_post_page(post_id: str):
    """Page de partage d'un post"""
    from app.services.post_service import PostService
    from uuid import UUID
    
    try:
        post_data = await PostService.get_post_by_id(UUID(post_id))
        if not post_data:
            return {"error": "Post non trouvé"}
        
        post = post_data["post"]
        
        # Générer une page HTML simple pour le partage
        html_content = f"""
        <!DOCTYPE html>
        <html lang="fr">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Publication GHOST - {post.user.alias}</title>
            <meta property="og:title" content="Publication de {post.user.alias} sur GHOST">
            <meta property="og:description" content="{post.content[:100]}{'...' if len(post.content) > 100 else ''}">
            <meta property="og:type" content="article">
            <meta property="og:url" content="{settings.HOST}:{settings.PORT}/post/{post_id}">
            {f'<meta property="og:image" content="{post.media_url}">' if post.media_url else ''}
            <style>
                body {{ font-family: Arial, sans-serif; max-width: 600px; margin: 50px auto; padding: 20px; }}
                .post {{ border: 1px solid #ddd; border-radius: 12px; padding: 20px; }}
                .author {{ display: flex; align-items: center; margin-bottom: 15px; }}
                .avatar {{ width: 40px; height: 40px; border-radius: 50%; background: #f0f0f0; display: flex; align-items: center; justify-content: center; margin-right: 12px; }}
                .content {{ font-size: 16px; line-height: 1.5; }}
                .media {{ margin: 15px 0; max-width: 100%; }}
                .cta {{ text-align: center; margin-top: 20px; }}
                .btn {{ background: #007bff; color: white; padding: 12px 24px; text-decoration: none; border-radius: 6px; }}
            </style>
        </head>
        <body>
            <div class="post">
                <div class="author">
                    <div class="avatar">👻</div>
                    <div>
                        <strong>{post.user.alias}</strong>
                        <div style="color: #666; font-size: 14px;">{post.region}</div>
                    </div>
                </div>
                <div class="content">{post.content}</div>
                {f'<img src="{post.media_url}" class="media" alt="Média du post">' if post.media_url and post.type == 'image' else ''}
                {f'<video src="{post.media_url}" class="media" controls></video>' if post.media_url and post.type == 'video' else ''}
                <div class="cta">
                    <a href="ghost://post/{post_id}" class="btn">Ouvrir dans GHOST</a>
                </div>
            </div>
        </body>
        </html>
        """
        
        from fastapi.responses import HTMLResponse
        return HTMLResponse(content=html_content)
        
    except Exception as e:
        from fastapi.responses import HTMLResponse
        return HTMLResponse(content=f"<h1>Erreur</h1><p>{str(e)}</p>", status_code=404)


@app.get("/post/{post_id}/embed")
async def get_post_embed(post_id: str):
    """Widget d'intégration d'un post"""
    from app.services.post_service import PostService
    from uuid import UUID
    
    try:
        post_data = await PostService.get_post_by_id(UUID(post_id))
        if not post_data:
            return {"error": "Post non trouvé"}
        
        post = post_data["post"]
        
        # Générer un widget HTML pour l'intégration
        html_content = f"""
        <!DOCTYPE html>
        <html lang="fr">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Widget GHOST</title>
            <style>
                body {{ margin: 0; font-family: Arial, sans-serif; }}
                .widget {{ border: 1px solid #ddd; border-radius: 8px; padding: 15px; background: white; }}
                .author {{ display: flex; align-items: center; margin-bottom: 10px; }}
                .avatar {{ width: 32px; height: 32px; border-radius: 50%; background: #f0f0f0; display: flex; align-items: center; justify-content: center; margin-right: 8px; font-size: 16px; }}
                .content {{ font-size: 14px; line-height: 1.4; }}
                .footer {{ margin-top: 10px; font-size: 12px; color: #666; }}
            </style>
        </head>
        <body>
            <div class="widget">
                <div class="author">
                    <div class="avatar">👻</div>
                    <strong>{post.user.alias}</strong>
                </div>
                <div class="content">{post.content[:200]}{'...' if len(post.content) > 200 else ''}</div>
                <div class="footer">
                    Publié sur GHOST • {post.region}
                </div>
            </div>
        </body>
        </html>
        """
        
        from fastapi.responses import HTMLResponse
        return HTMLResponse(content=html_content)
        
    except Exception as e:
        from fastapi.responses import HTMLResponse
        return HTMLResponse(content=f"<p>Erreur: {str(e)}</p>", status_code=404)


@app.get("/api/debug/users-posts")
async def debug_users_posts():
    """Debug des utilisateurs et posts pour diagnostiquer les problèmes"""
    from app.models import User, Post
    
    try:
        # Lister tous les utilisateurs
        users = await User.all()
        users_data = []
        
        for user in users:
            user_posts_count = await Post.filter(user=user).count()
            users_data.append({
                "id": str(user.id),
                "alias": user.alias,
                "region": user.region,
                "created_at": user.created_at,
                "posts_count": user_posts_count
            })
        
        # Lister tous les posts avec leurs utilisateurs
        posts = await Post.all().prefetch_related('user')
        posts_data = []
        
        for post in posts:
            posts_data.append({
                "id": str(post.id),
                "content": post.content[:50] + "..." if len(post.content) > 50 else post.content,
                "user_id": str(post.user.id),
                "user_alias": post.user.alias,
                "region": post.region,
                "created_at": post.created_at
            })
        
        return {
            "users_count": len(users),
            "posts_count": len(posts),
            "users": users_data,
            "posts": posts_data
        }
    except Exception as e:
        return {
            "error": str(e),
            "message": "Erreur lors du debug"
        }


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