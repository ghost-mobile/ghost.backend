"""
Service d'authentification avec séparation claire inscription/connexion
"""
from datetime import datetime
from typing import Optional
from uuid import UUID
from app.models import User
from app.schemas import AuthResponse, UserResponse
from app.services.user_service import UserService
from app.utils.auth import create_access_token
from app.utils.generators import AliasGenerator, AvatarGenerator
from app.core.exceptions import DeviceAlreadyRegisteredException, DeviceNotRegisteredException, InvalidCredentialsException


class AuthService:
    """Service pour l'authentification avec séparation inscription/connexion"""

    @staticmethod
    async def register(key_hash: str, device_id: str, device_fingerprint: Optional[str] = None) -> AuthResponse:
        """
        Inscription d'un nouvel utilisateur
        Règles:
        - Un device_id ne peut s'inscrire qu'une seule fois
        - La clé utilisateur doit être unique
        """
        # Vérifier si l'appareil est déjà enregistré
        existing_device = await User.get_or_none(device_id=device_id)
        if existing_device:
            raise DeviceAlreadyRegisteredException("Cet appareil est déjà enregistré")

        # Vérifier si la clé existe déjà (sécurité supplémentaire)
        existing_key = await User.get_or_none(key_hash=key_hash)
        if existing_key:
            raise InvalidCredentialsException("Cette clé est déjà utilisée")

        # Créer le nouvel utilisateur
        return await AuthService._create_new_user(key_hash, device_id, device_fingerprint)

    @staticmethod
    async def login(key_hash: str, device_id: str, password: Optional[str] = None) -> AuthResponse:
        """
        Connexion d'un utilisateur existant
        Règles:
        - L'appareil doit être déjà enregistré
        - La clé utilisateur doit correspondre à l'appareil
        - Mot de passe optionnel si défini
        """
        # Vérifier si l'appareil est enregistré
        user = await User.get_or_none(device_id=device_id)
        if not user:
            raise DeviceNotRegisteredException("Cet appareil n'est pas enregistré")

        # Vérifier la correspondance clé/appareil
        if user.key_hash != key_hash:
            raise InvalidCredentialsException("Clé utilisateur invalide pour cet appareil")

        # Vérifier le mot de passe si défini
        if user.password_hash and password:
            from app.utils.auth import verify_password
            if not verify_password(password, user.password_hash):
                raise InvalidCredentialsException("Mot de passe incorrect")

        # Mettre à jour last_login
        user.last_login = datetime.utcnow()
        await user.save()

        # Générer le token
        access_token = create_access_token(data={"sub": str(user.id)})
        user_response = UserResponse.from_orm(user)

        return AuthResponse(
            access_token=access_token,
            token_type="bearer",
            user=user_response
        )

    @staticmethod
    async def _create_new_user(key_hash: str, device_id: str, device_fingerprint: Optional[str] = None) -> AuthResponse:
        """Crée un nouvel utilisateur lors de l'inscription"""
        # Générer les données anonymes
        alias = AliasGenerator.generate()
        avatar = AvatarGenerator.generate()
        region = "Anonyme"  # Région par défaut pour anonymat

        # Créer l'utilisateur avec device_id
        user = await User.create(
            alias=alias,
            avatar=avatar,
            region=region,
            key_hash=key_hash,
            device_id=device_id,
            device_fingerprint=device_fingerprint,
            last_login=datetime.utcnow()
        )

        # Générer le token
        access_token = create_access_token(data={"sub": str(user.id)})
        user_response = UserResponse.from_orm(user)

        return AuthResponse(
            access_token=access_token,
            token_type="bearer",
            user=user_response
        )

    @staticmethod
    async def check_device_status(device_id: str) -> dict:
        """
        Vérifie le statut d'un appareil
        Retourne: {"registered": bool, "user_id": str|None}
        """
        user = await User.get_or_none(device_id=device_id)
        return {
            "registered": user is not None,
            "user_id": str(user.id) if user else None
        }

    @staticmethod
    async def set_password(user_id: UUID, password: str):
        """Définit un mot de passe pour l'utilisateur"""
        from app.utils.auth import hash_password

        user = await UserService.get_user_by_id(user_id)
        user.password_hash = hash_password(password)
        await user.save()

    # DEPRECATED - À supprimer après migration
    @staticmethod
    async def register_or_login(key_hash: str, device_hash: Optional[str] = None) -> AuthResponse:
        """
        DEPRECATED: Utiliser register() ou login() à la place
        Cette méthode sera supprimée dans une version future
        """
        import warnings
        warnings.warn(
            "register_or_login est déprécié. Utilisez register() ou login()",
            DeprecationWarning,
            stacklevel=2
        )
        
        # Logique temporaire pour la rétrocompatibilité
        existing_user = await User.get_or_none(key_hash=key_hash)
        if existing_user:
            return await AuthService.login(key_hash, existing_user.device_id or device_hash or "unknown")
        else:
            return await AuthService.register(key_hash, device_hash or "unknown")