"""
Dépendances FastAPI pour l'authentification et la validation
"""
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.models import User
from app.utils.auth import verify_token, get_user_id_from_token


# Security scheme
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> User:
    """Get current authenticated user"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # Verify token
        subject = verify_token(credentials.credentials)
        if subject is None:
            raise credentials_exception
        
        # Get user from database
        user = await User.get_or_none(id=subject)
        if user is None:
            raise credentials_exception
        
        return user
    except Exception:
        raise credentials_exception


async def get_current_user_optional(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)
) -> Optional[User]:
    """Get current user if authenticated, None otherwise"""
    if not credentials:
        return None
    
    try:
        subject = verify_token(credentials.credentials)
        if subject is None:
            return None
        
        user = await User.get_or_none(id=subject)
        return user
    except Exception:
        return None