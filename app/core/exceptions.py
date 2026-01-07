"""
Exceptions personnalisées pour l'application avec sécurité renforcée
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


class AuthenticationError(GhostException):
    """Exception for authentication failures"""
    
    def __init__(self, message: str = "Échec de l'authentification"):
        super().__init__(
            message=message,
            status_code=401
        )


class AuthorizationError(GhostException):
    """Exception for authorization failures"""
    
    def __init__(self, message: str = "Accès non autorisé"):
        super().__init__(
            message=message,
            status_code=403
        )


class TokenExpiredError(AuthenticationError):
    """Exception for expired tokens"""
    
    def __init__(self):
        super().__init__("Token expiré")


class InvalidTokenError(AuthenticationError):
    """Exception for invalid tokens"""
    
    def __init__(self):
        super().__init__("Token invalide")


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


class RateLimitException(GhostException):
    """Exception for rate limiting"""
    
    def __init__(self, message: str = "Limite de taux dépassée"):
        super().__init__(
            message=message,
            status_code=429
        )


class FileUploadException(GhostException):
    """Exception for file upload errors"""
    
    def __init__(self, message: str = "Erreur lors du téléchargement du fichier"):
        super().__init__(
            message=message,
            status_code=400
        )

class DeviceAlreadyRegisteredException(GhostException):
    """Exception levée quand un appareil tente de s'inscrire plusieurs fois"""
    
    def __init__(self, message: str = "Cet appareil est déjà enregistré"):
        super().__init__(
            message=message,
            status_code=409  # Conflict
        )


class DeviceNotRegisteredException(GhostException):
    """Exception levée quand un appareil non enregistré tente de se connecter"""
    
    def __init__(self, message: str = "Cet appareil n'est pas enregistré"):
        super().__init__(
            message=message,
            status_code=404  # Not Found
        )


class InvalidCredentialsException(GhostException):
    """Exception levée pour des identifiants invalides"""
    
    def __init__(self, message: str = "Identifiants invalides"):
        super().__init__(
            message=message,
            status_code=401  # Unauthorized
        )