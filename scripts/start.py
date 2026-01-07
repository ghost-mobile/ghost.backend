#!/usr/bin/env python3
"""
Script de démarrage sécurisé pour GHOST API
"""
import os
import sys
import asyncio
import uvicorn
from pathlib import Path

# Add the parent directory to the path
sys.path.append(str(Path(__file__).parent.parent))

from app.core.config import settings


def main():
    """Start the GHOST API server"""
    
    # Check if .env file exists
    env_file = Path(".env")
    if not env_file.exists():
        print("❌ Fichier .env non trouvé!")
        print("📝 Copiez .env.example vers .env et configurez les variables")
        sys.exit(1)
    
    # Check required environment variables
    required_vars = [
        "DB_USER", "DB_PASSWORD", "DB_NAME", 
        "SECRET_KEY", "JWT_SECRET_KEY"
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Variables d'environnement manquantes: {', '.join(missing_vars)}")
        sys.exit(1)
    
    # Configuration optimisée pour Windows
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    print("🚀 Démarrage de GHOST API...")
    print(f"🌐 Mode: {'Développement' if settings.DEBUG else 'Production'}")
    print(f"🔗 URL: http://{settings.HOST}:{settings.PORT}")
    
    # Start server
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info" if settings.DEBUG else "warning",
        loop="asyncio",
        ws_ping_interval=None,
        ws_ping_timeout=None,
        timeout_keep_alive=30,
        limit_concurrency=settings.MAX_CONNECTIONS,
        backlog=50
    )


if __name__ == "__main__":
    main()