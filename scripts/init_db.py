#!/usr/bin/env python3
"""
Script d'initialisation de la base de données
"""
import asyncio
import sys
from pathlib import Path

# Add the parent directory to the path
sys.path.append(str(Path(__file__).parent.parent))

from app.core.database import init_database, close_database
from app.core.config import settings


async def init_db():
    """Initialize database with tables"""
    try:
        print("🔄 Initialisation de la base de données...")
        await init_database()
        print("✅ Base de données initialisée avec succès!")
        
        # Test connection
        from app.core.database import check_database_health
        if await check_database_health():
            print("✅ Connexion à la base de données vérifiée!")
        else:
            print("❌ Problème de connexion à la base de données")
            
    except Exception as e:
        print(f"❌ Erreur lors de l'initialisation: {e}")
        sys.exit(1)
    finally:
        await close_database()


def main():
    """Main function"""
    print(f"🗄️  Initialisation de la base de données GHOST")
    print(f"📍 Host: {settings.DB_HOST}:{settings.DB_PORT}")
    print(f"🏷️  Database: {settings.DB_NAME}")
    
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    asyncio.run(init_db())


if __name__ == "__main__":
    main()