"""
Configuration centralisée de l'application
"""
import os
from typing import List
try:
    from pydantic_settings import BaseSettings
except ImportError:
    from pydantic import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Configuration de l'application avec validation Pydantic"""
    
    # Application
    APP_NAME: str = "GHOST API"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = "API Backend pour l'application GHOST - Réseau social anonyme local"
    DEBUG: bool = Field(default=False, env="DEBUG")
    
    # Database
    DB_USER: str = Field(..., env="DB_USER")
    DB_PASSWORD: str = Field(..., env="DB_PASSWORD")
    DB_HOST: str = Field(default="localhost", env="DB_HOST")
    DB_PORT: int = Field(default=5432, env="DB_PORT")
    DB_NAME: str = Field(..., env="DB_NAME")
    
    # Security
    SECRET_KEY: str = Field(..., env="SECRET_KEY")
    ALGORITHM: str = Field(default="HS256", env="ALGORITHM")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    
    # Server - Configuration pour tests massifs
    HOST: str = Field(default="0.0.0.0", env="HOST")
    PORT: int = Field(default=8000, env="PORT")
    WORKERS: int = Field(default=4, env="WORKERS")
    MAX_CONNECTIONS: int = Field(default=1000, env="MAX_CONNECTIONS")
    KEEPALIVE_TIMEOUT: int = Field(default=65, env="KEEPALIVE_TIMEOUT")
    
    # CORS - Configuration pour tests massifs et production mondiale
    ALLOWED_ORIGINS: str = Field(default="*", env="ALLOWED_ORIGINS")
    CORS_ALLOW_ALL_ORIGINS: bool = Field(default=True, env="CORS_ALLOW_ALL_ORIGINS")
    CORS_ALLOW_CREDENTIALS: bool = Field(default=True, env="CORS_ALLOW_CREDENTIALS")
    
    # File Upload
    UPLOAD_DIR: str = Field(default="uploads", env="UPLOAD_DIR")
    MAX_FILE_SIZE: int = Field(default=10485760, env="MAX_FILE_SIZE")  # 10MB
    
    # Pagination
    DEFAULT_PAGE_SIZE: int = Field(default=20, env="DEFAULT_PAGE_SIZE")
    MAX_PAGE_SIZE: int = Field(default=100, env="MAX_PAGE_SIZE")
    
    # Cache
    CACHE_TTL: int = Field(default=300, env="CACHE_TTL")  # 5 minutes
    
    @property
    def database_url(self) -> str:
        """URL de connexion à la base de données"""
        return f"postgres://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
    
    @property
    def allowed_origins_list(self) -> List[str]:
        """Liste des origines autorisées pour CORS"""
        if self.ALLOWED_ORIGINS == "*":
            return ["*"]
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Instance globale des paramètres
settings = Settings()