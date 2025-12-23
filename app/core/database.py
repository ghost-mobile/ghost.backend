"""
Configuration et gestion de la base de données
"""
from tortoise import Tortoise
from app.core.config import settings


TORTOISE_ORM = {
    "connections": {"default": settings.database_url},
    "apps": {
        "models": {
            "models": ["app.models", "aerich.models"],
            "default_connection": "default",
        },
    },
}


async def init_database():
    """Initialise la connexion à la base de données"""
    await Tortoise.init(
        db_url=settings.database_url,
        modules={"models": ["app.models"]}
    )
    await Tortoise.generate_schemas()


async def close_database():
    """Ferme la connexion à la base de données"""
    await Tortoise.close_connections()