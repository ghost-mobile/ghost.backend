"""
Configuration et gestion de la base de données avec sécurité renforcée
"""
import logging
from tortoise import Tortoise
from tortoise.exceptions import DBConnectionError
from app.core.config import settings

logger = logging.getLogger(__name__)

TORTOISE_ORM = {
    "connections": {
        "default": {
            "engine": "tortoise.backends.asyncpg",
            "credentials": {
                "host": settings.DB_HOST,
                "port": settings.DB_PORT,
                "user": settings.DB_USER,
                "password": settings.DB_PASSWORD,
                "database": settings.DB_NAME,
                "minsize": 1,
                "maxsize": 10,
                "ssl": "prefer",  # Use SSL if available
                "command_timeout": 60,
            }
        }
    },
    "apps": {
        "models": {
            "models": ["app.models", "aerich.models"],
            "default_connection": "default",
        },
    },
    "use_tz": True,
    "timezone": "UTC",
}


async def init_database():
    """Initialize database connection with error handling"""
    try:
        await Tortoise.init(config=TORTOISE_ORM)
        await Tortoise.generate_schemas()
        logger.info("Database connected successfully")
    except DBConnectionError as e:
        logger.error(f"Failed to connect to database: {e}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error during database initialization: {e}")
        raise


async def close_database():
    """Close database connection"""
    try:
        await Tortoise.close_connections()
        logger.info("Database connection closed")
    except Exception as e:
        logger.error(f"Error closing database connection: {e}")


async def check_database_health() -> bool:
    """Check if database connection is healthy"""
    try:
        from tortoise import connections
        conn = connections.get("default")
        await conn.execute_query("SELECT 1")
        return True
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        return False