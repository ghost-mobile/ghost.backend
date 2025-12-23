"""
Exceptions personnalisées pour l'application
"""
from typing import Any, Dict, Optional


class GhostException(Exception):
    """Exception de base pour l'application GHOST"""
    
    def __init__(
        self,
        message: str,
        status_code: int = 400,
        details: Optional[Dict[str, Any]] = None
    ):
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class UserNotFoundException(GhostException):
    """Exception levée quand un utilisateur n'est pas trouvé"""
    
    def __init__(self, user_id: str):
        super().__init__(
            message=f"Utilisateur {user_id} non trouvé",
            status_code=404,
            details={"user_id": user_id}
        )


class PostNotFoundException(GhostException):
    """Exception levée quand un post n'est pas trouvé"""
    
    def __init__(self, post_id: str):
        super().__init__(
            message=f"Post {post_id} non trouvé",
            status_code=404,
            details={"post_id": post_id}
        )


class CommentNotFoundException(GhostException):
    """Exception levée quand un commentaire n'est pas trouvé"""
    
    def __init__(self, comment_id: str):
        super().__init__(
            message=f"Commentaire {comment_id} non trouvé",
            status_code=404,
            details={"comment_id": comment_id}
        )


class UnauthorizedException(GhostException):
    """Exception levée pour les actions non autorisées"""
    
    def __init__(self, message: str = "Action non autorisée"):
        super().__init__(
            message=message,
            status_code=403
        )


class ValidationException(GhostException):
    """Exception levée pour les erreurs de validation"""
    
    def __init__(self, message: str, field: Optional[str] = None):
        details = {"field": field} if field else {}
        super().__init__(
            message=message,
            status_code=422,
            details=details
        )


class DatabaseException(GhostException):
    """Exception levée pour les erreurs de base de données"""
    
    def __init__(self, message: str = "Erreur de base de données"):
        super().__init__(
            message=message,
            status_code=500
        )