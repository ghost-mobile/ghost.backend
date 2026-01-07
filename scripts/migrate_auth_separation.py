#!/usr/bin/env python3
"""
Script de migration pour séparer inscription et connexion
Ajoute les champs device_id et device_fingerprint au modèle User
"""
import asyncio
import sys
import os

# Ajouter le répertoire parent au path pour importer les modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tortoise import Tortoise
from app.core.config import settings
from app.models import User


async def migrate_auth_separation():
    """Migration pour séparer inscription et connexion"""
    
    # Initialiser Tortoise ORM
    await Tortoise.init(
        db_url=settings.database_url,
        modules={"models": ["app.models"]}
    )
    
    try:
        print("🔄 Début de la migration d'authentification...")
        
        # Générer et exécuter les migrations (cela va créer les nouvelles colonnes)
        print("📊 Génération des schémas de base de données...")
        await Tortoise.generate_schemas()
        
        print("✅ Migration terminée avec succès!")
        print("ℹ️ Les nouvelles colonnes device_id et device_fingerprint ont été ajoutées.")
        print("ℹ️ Les utilisateurs existants auront device_id=NULL jusqu'à leur prochaine connexion.")
        
    except Exception as e:
        print(f"❌ Erreur lors de la migration: {e}")
        raise
    finally:
        await Tortoise.close_connections()


async def check_migration_status():
    """Vérifie le statut de la migration"""
    
    await Tortoise.init(
        db_url=settings.database_url,
        modules={"models": ["app.models"]}
    )
    
    try:
        total_users = await User.all().count()
        users_with_device_id = await User.filter(device_id__not_isnull=True).count()
        users_without_device_id = total_users - users_with_device_id
        
        print(f"📊 Statut de la migration:")
        print(f"   Total utilisateurs: {total_users}")
        print(f"   Avec device_id: {users_with_device_id}")
        print(f"   Sans device_id: {users_without_device_id}")
        
        if users_without_device_id == 0:
            print("✅ Migration complète!")
        else:
            print("⚠️ Migration incomplète - certains utilisateurs n'ont pas de device_id")
            
    except Exception as e:
        print(f"❌ Erreur lors de la vérification: {e}")
        raise
    finally:
        await Tortoise.close_connections()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Migration d'authentification")
    parser.add_argument("action", choices=["migrate", "status"], 
                       help="Action à effectuer")
    
    args = parser.parse_args()
    
    if args.action == "migrate":
        asyncio.run(migrate_auth_separation())
    elif args.action == "status":
        asyncio.run(check_migration_status())