#!/usr/bin/env python3
"""
Script pour vérifier la structure de la base de données
"""
import asyncio
import sys
import os

# Ajouter le répertoire parent au path pour importer les modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tortoise import Tortoise
from app.core.config import settings


async def check_db_structure():
    """Vérifier la structure de la base de données"""
    
    # Initialiser Tortoise ORM
    await Tortoise.init(
        db_url=settings.database_url,
        modules={"models": ["app.models"]}
    )
    
    try:
        print("🔍 Vérification de la structure de la base de données...")
        
        # Obtenir la connexion à la base de données
        connection = Tortoise.get_connection("default")
        
        # Vérifier si la table users existe
        result = await connection.execute_query("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public' AND table_name = 'users';
        """)
        
        if result[1]:
            print("✅ Table 'users' existe")
            
            # Vérifier les colonnes de la table users
            columns_result = await connection.execute_query("""
                SELECT column_name, data_type, is_nullable
                FROM information_schema.columns 
                WHERE table_name = 'users' 
                ORDER BY ordinal_position;
            """)
            
            print("\n📋 Colonnes de la table 'users':")
            for row in columns_result[1]:
                column_name, data_type, is_nullable = row
                print(f"  - {column_name}: {data_type} ({'NULL' if is_nullable == 'YES' else 'NOT NULL'})")
        else:
            print("❌ Table 'users' n'existe pas")
        
        # Lister toutes les tables
        all_tables_result = await connection.execute_query("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name;
        """)
        
        print("\n📋 Toutes les tables dans la base de données:")
        for row in all_tables_result[1]:
            print(f"  - {row[0]}")
        
    except Exception as e:
        print(f"❌ Erreur lors de la vérification: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await Tortoise.close_connections()


if __name__ == "__main__":
    asyncio.run(check_db_structure())