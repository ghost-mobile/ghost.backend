"""
Service de gestion des utilisateurs
"""
from typing import Optional
from uuid import UUID
from app.models import User
from app.schemas import UserCreate
from app.utils.generators import AliasGenerator, AvatarGenerator
from app.utils.validators import AliasValidator, RegionValidator
from app.core.exceptions import UserNotFoundException, ValidationException


class UserService:
    """Service pour la gestion des utilisateurs"""
    
    @staticmethod
    async def create_user(user_data: UserCreate) -> User:
        """Crée un nouvel utilisateur avec validation"""
        try:
            # Validation des données
            region = RegionValidator.validate_region(user_data.region)

            # Génération de l'alias si non fourni
            alias = user_data.alias
            if not alias:
                alias = AliasGenerator.generate()
            else:
                alias = AliasValidator.validate_alias(alias)

            # Génération de l'avatar si non fourni
            avatar = user_data.avatar
            if not avatar:
                avatar = AvatarGenerator.generate()

            # Création de l'utilisateur
            user = await User.create(
                alias=alias,
                avatar=avatar,
                region=region,
                key_hash=user_data.key_hash,
                device_hash=user_data.device_hash,
                notification_token=user_data.notification_token
            )

            return user

        except Exception as e:
            if isinstance(e, ValidationException):
                raise e
            raise ValidationException(f"Erreur lors de la création de l'utilisateur: {str(e)}")
    
    @staticmethod
    async def get_user_by_id(user_id: UUID) -> User:
        """Récupère un utilisateur par son ID"""
        user = await User.get_or_none(id=user_id)
        if not user:
            raise UserNotFoundException(str(user_id))
        return user
    
    @staticmethod
    async def update_user_avatar(user_id: UUID) -> User:
        """Génère un nouvel avatar pour un utilisateur"""
        user = await UserService.get_user_by_id(user_id)
        user.avatar = AvatarGenerator.generate()
        await user.save()
        return user
    
    @staticmethod
    async def update_user_alias(user_id: UUID) -> User:
        """Génère un nouvel alias pour un utilisateur"""
        user = await UserService.get_user_by_id(user_id)
        user.alias = AliasGenerator.generate()
        await user.save()
        return user
    
    @staticmethod
    async def update_user_region(user_id: UUID, region: str) -> User:
        """Met à jour la région d'un utilisateur"""
        user = await UserService.get_user_by_id(user_id)
        validated_region = RegionValidator.validate_region(region)
        user.region = validated_region
        await user.save()
        return user
    
    @staticmethod
    async def update_notification_token(user_id: UUID, token: Optional[str]) -> User:
        """Met à jour le token de notification d'un utilisateur"""
        user = await UserService.get_user_by_id(user_id)
        user.notification_token = token
        await user.save()
        return user
    
    @staticmethod
    async def delete_user(user_id: UUID) -> bool:
        """Supprime un utilisateur et toutes ses données"""
        user = await UserService.get_user_by_id(user_id)
        
        # Supprimer tous les posts de l'utilisateur
        await user.posts.all().delete()
        
        # Supprimer toutes les réactions de l'utilisateur
        await user.reactions.all().delete()
        
        # Supprimer tous les commentaires de l'utilisateur
        await user.comments.all().delete()
        
        # Supprimer l'utilisateur
        await user.delete()
        
        return True