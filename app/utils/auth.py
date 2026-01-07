"""
Utilitaires d'authentification JWT avec sécurité renforcée
"""
import hashlib
from datetime import datetime, timedelta
from typing import Optional, Union, Any
from uuid import UUID
from passlib.context import CryptContext
from passlib.hash import argon2
from jose import jwt, JWTError
from app.core.config import settings


# Configuration Argon2 sécurisée
pwd_context = CryptContext(
    schemes=["argon2"],
    deprecated="auto",
    argon2__time_cost=2,
    argon2__memory_cost=65536,
    argon2__parallelism=1,
)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=30)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return encoded_jwt


def verify_token(token: str) -> Optional[str]:
    """Verify JWT token and return subject"""
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        subject: str = payload.get("sub")
        return subject
    except JWTError:
        return None


def get_password_hash(password: str) -> str:
    """Hash password using Argon2"""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash"""
    return pwd_context.verify(plain_password, hashed_password)


def hash_key(key: str) -> str:
    """Hash user key using SHA256"""
    return hashlib.sha256(key.encode()).hexdigest()


def get_user_id_from_token(token: str) -> Optional[UUID]:
    """Extract user ID from token"""
    subject = verify_token(token)
    if subject:
        try:
            return UUID(subject)
        except ValueError:
            return None
    return None


# Legacy functions for backward compatibility
def hash_password(password: str) -> str:
    """Legacy function - use get_password_hash instead"""
    return get_password_hash(password)