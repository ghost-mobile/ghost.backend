#!/usr/bin/env python3
"""
Script pour forcer la mise à jour du schéma de base de données
"""
import asyncio
import sys
import os

# Ajouter le répertoire parent au path pour importer les modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tortoise import Tortoise
from app.core.config import settings


async def force_schema_update():
    """Force la mise à jour du schéma de base de données"""
    
    # Initialiser Tortoise ORM
    await Tortoise.init(
        db_url=settings.database_url,
        modules={"models": ["app.models"]}
    )
    
    try:
        print("🔄 Mise à jour forcée du schéma de base de données...")
        
        # Obtenir la connexion à la base de données
        connection = Tortoise.get_connection("default")
        
        print("📊 Ajout des colonnes manquantes à la table users...")
        
        # Ajouter les colonnes manquantes une par une
        columns_to_add = [
            ("key_hash", "VARCHAR(64) UNIQUE"),
            ("password_hash", "VARCHAR(255)"),
            ("device_id", "VARCHAR(255) UNIQUE"),
            ("device_fingerprint", "VARCHAR(255)"),
            ("device_hash", "VARCHAR(64)"),
            ("last_login", "TIMESTAMP WITH TIME ZONE")
        ]
        
        for column_name, column_type in columns_to_add:
            try:
                await connection.execute_query(f"""
                    ALTER TABLE users 
                    ADD COLUMN IF NOT EXISTS {column_name} {column_type};
                """)
                print(f"✅ Colonne '{column_name}' ajoutée")
            except Exception as e:
                print(f"⚠️ Erreur lors de l'ajout de '{column_name}': {e}")
        
        print("✅ Mise à jour du schéma terminée!")
        
        # Vérifier les colonnes ajoutées
        columns_result = await connection.execute_query("""
            SELECT column_name, data_type, is_nullable
            FROM information_schema.columns 
            WHERE table_name = 'users' 
            ORDER BY ordinal_position;
        """)
        
        print("\n📋 Colonnes de la table 'users' après mise à jour:")
        for row in columns_result[1]:
            column_name, data_type, is_nullable = row
            print(f"  - {column_name}: {data_type} ({'NULL' if is_nullable == 'YES' else 'NOT NULL'})")
        
    except Exception as e:
        print(f"❌ Erreur lors de la mise à jour: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await Tortoise.close_connections()


if __name__ == "__main__":
    asyncio.run(force_schema_update())