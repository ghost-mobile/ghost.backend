from typing import Optional, List
from uuid import UUID
from app.crud.base import CRUDBase
from app.models import User
from app.schemas import UserCreate, UserResponse
from app.utils.auth import get_password_hash, verify_password


class CRUDUser(CRUDBase[User, UserCreate, UserResponse]):
    async def get_by_key_hash(self, *, key_hash: str) -> Optional[User]:
        """Get user by key hash"""
        return await User.get_or_none(key_hash=key_hash)

    async def get_by_alias(self, *, alias: str) -> Optional[User]:
        """Get user by alias"""
        return await User.get_or_none(alias=alias)

    async def create_user(self, *, obj_in: UserCreate) -> User:
        """Create a new user with hashed key"""
        user_data = obj_in.model_dump()
        
        # Generate unique alias if not provided
        if not user_data.get("alias"):
            from app.utils.generators import generate_unique_alias
            user_data["alias"] = await generate_unique_alias()
        
        # Generate avatar if not provided
        if not user_data.get("avatar"):
            from app.utils.generators import generate_avatar
            user_data["avatar"] = generate_avatar()
        
        db_user = await User.create(**user_data)
        return db_user

    async def authenticate(self, *, key_hash: str, password: Optional[str] = None) -> Optional[User]:
        """Authenticate user by key hash and optional password"""
        user = await self.get_by_key_hash(key_hash=key_hash)
        if not user:
            return None
        
        # If user has password set, verify it
        if user.password_hash and password:
            if not verify_password(password, user.password_hash):
                return None
        elif user.password_hash and not password:
            # Password required but not provided
            return None
        
        return user

    async def set_password(self, *, user: User, password: str) -> User:
        """Set password for user"""
        user.password_hash = get_password_hash(password)
        await user.save()
        return user

    async def update_last_login(self, *, user: User) -> User:
        """Update user's last login timestamp"""
        from datetime import datetime
        user.last_login = datetime.utcnow()
        await user.save()
        return user

    async def get_user_stats(self, *, user_id: UUID) -> dict:
        """Get user statistics"""
        from app.models import Post, PostReaction, Comment
        
        user = await self.get(user_id)
        if not user:
            return {}
        
        # Count user's posts
        posts_count = await Post.filter(user=user).count()
        
        # Count reactions received on user's posts
        user_posts = await Post.filter(user=user).all()
        reactions_received = 0
        comments_received = 0
        
        for post in user_posts:
            reactions_received += await PostReaction.filter(post=post).count()
            comments_received += await Comment.filter(post=post).count()
        
        return {
            "posts_count": posts_count,
            "reactions_received": reactions_received,
            "comments_received": comments_received
        }


user = CRUDUser(User)