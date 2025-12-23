"""
Validateurs personnalisés pour l'application
"""
import re
from typing import Optional
from app.core.exceptions import ValidationException


class ContentValidator:
    """Validateur pour le contenu des posts et commentaires"""
    
    MIN_CONTENT_LENGTH = 1
    MAX_CONTENT_LENGTH = 2000
    MAX_COMMENT_LENGTH = 1000
    
    @classmethod
    def validate_post_content(cls, content: str) -> str:
        """Valide le contenu d'un post"""
        if not content or len(content.strip()) < cls.MIN_CONTENT_LENGTH:
            raise ValidationException("Le contenu ne peut pas être vide", "content")
        
        if len(content) > cls.MAX_CONTENT_LENGTH:
            raise ValidationException(
                f"Le contenu ne peut pas dépasser {cls.MAX_CONTENT_LENGTH} caractères",
                "content"
            )
        
        return content.strip()
    
    @classmethod
    def validate_comment_content(cls, content: str) -> str:
        """Valide le contenu d'un commentaire"""
        if not content or len(content.strip()) < cls.MIN_CONTENT_LENGTH:
            raise ValidationException("Le commentaire ne peut pas être vide", "text")
        
        if len(content) > cls.MAX_COMMENT_LENGTH:
            raise ValidationException(
                f"Le commentaire ne peut pas dépasser {cls.MAX_COMMENT_LENGTH} caractères",
                "text"
            )
        
        return content.strip()


class RegionValidator:
    """Validateur pour les régions"""
    
    MIN_REGION_LENGTH = 2
    MAX_REGION_LENGTH = 100
    REGION_PATTERN = re.compile(r'^[a-zA-ZÀ-ÿ0-9\s,.-]+$')
    
    @classmethod
    def validate_region(cls, region: str) -> str:
        """Valide une région"""
        if not region or len(region.strip()) < cls.MIN_REGION_LENGTH:
            raise ValidationException("La région ne peut pas être vide", "region")
        
        if len(region) > cls.MAX_REGION_LENGTH:
            raise ValidationException(
                f"La région ne peut pas dépasser {cls.MAX_REGION_LENGTH} caractères",
                "region"
            )
        
        if not cls.REGION_PATTERN.match(region):
            raise ValidationException("Format de région invalide", "region")
        
        return region.strip()


class AliasValidator:
    """Validateur pour les alias d'utilisateurs"""
    
    MIN_ALIAS_LENGTH = 3
    MAX_ALIAS_LENGTH = 50
    ALIAS_PATTERN = re.compile(r'^[a-zA-ZÀ-ÿ0-9#\s]+$')
    
    @classmethod
    def validate_alias(cls, alias: str) -> str:
        """Valide un alias d'utilisateur"""
        if not alias or len(alias.strip()) < cls.MIN_ALIAS_LENGTH:
            raise ValidationException("L'alias ne peut pas être vide", "alias")
        
        if len(alias) > cls.MAX_ALIAS_LENGTH:
            raise ValidationException(
                f"L'alias ne peut pas dépasser {cls.MAX_ALIAS_LENGTH} caractères",
                "alias"
            )
        
        if not cls.ALIAS_PATTERN.match(alias):
            raise ValidationException("Format d'alias invalide", "alias")
        
        return alias.strip()


class MediaValidator:
    """Validateur pour les URLs de médias"""
    
    ALLOWED_EXTENSIONS = ['.jpg', '.jpeg', '.png', '.gif', '.mp4', '.mov', '.avi']
    MAX_URL_LENGTH = 500
    
    @classmethod
    def validate_media_url(cls, url: Optional[str]) -> Optional[str]:
        """Valide une URL de média"""
        if not url:
            return None
        
        if len(url) > cls.MAX_URL_LENGTH:
            raise ValidationException(
                f"L'URL ne peut pas dépasser {cls.MAX_URL_LENGTH} caractères",
                "media_url"
            )
        
        # Validation basique d'URL
        if not url.startswith(('http://', 'https://')):
            raise ValidationException("URL invalide", "media_url")
        
        return url.strip()