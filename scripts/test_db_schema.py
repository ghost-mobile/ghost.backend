#!/usr/bin/env python3
"""
Script pour tester le schéma de base de données
"""
import asyncio
import sys
import os

# Ajouter le répertoire parent au path pour importer les modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tortoise import Tortoise
from app.core.config import settings
from app.models import User


async def test_db_schema():
    """Test du schéma de base de données"""
    
    # Initialiser Tortoise ORM
    await Tortoise.init(
        db_url=settings.database_url,
        modules={"models": ["app.models"]}
    )
    
    try:
        print("🔍 Test du schéma de base de données...")
        
        # Tester la création d'un utilisateur avec les nouveaux champs
        test_user = await User.create(
            alias="TestUser",
            avatar={"color": "blue"},
            region="Test",
            key_hash="a" * 64,
            device_id="test_device_123",
            device_fingerprint="fp_test123"
        )
        
        print(f"✅ Utilisateur créé avec device_id: {test_user.device_id}")
        
        # Tester la recherche par device_id
        found_user = await User.get_or_none(device_id="test_device_123")
        if found_user:
            print(f"✅ Utilisateur trouvé par device_id: {found_user.alias}")
        else:
            print("❌ Utilisateur non trouvé par device_id")
        
        # Nettoyer
        await test_user.delete()
        print("🧹 Utilisateur de test supprimé")
        
        print("✅ Test du schéma réussi!")
        
    except Exception as e:
        print(f"❌ Erreur lors du test: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await Tortoise.close_connections()


if __name__ == "__main__":
    asyncio.run(test_db_schema())