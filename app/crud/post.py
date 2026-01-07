from typing import Optional, List, Dict, Any
from uuid import UUID
from datetime import datetime, timedelta
from app.crud.base import CRUDBase
from app.models import Post, User, PostReaction, Comment, PostSave, ReactionType
from app.schemas import PostCreate, PostResponse


class CRUDPost(CRUDBase[Post, PostCreate, PostResponse]):
    async def create_post(self, *, obj_in: PostCreate, user: User) -> Post:
        """Create a new post"""
        post_data = obj_in.model_dump()
        post_data["user"] = user
        
        db_post = await Post.create(**post_data)
        return db_post

    async def get_posts_by_user(
        self, *, user_id: UUID, skip: int = 0, limit: int = 20
    ) -> List[Post]:
        """Get posts by user with pagination"""
        return await Post.filter(user_id=user_id).prefetch_related('user').offset(skip).limit(limit)

    async def get_posts_by_region(
        self, *, region: str, skip: int = 0, limit: int = 20
    ) -> List[Post]:
        """Get posts by region with pagination"""
        return await Post.filter(region=region).prefetch_related('user').offset(skip).limit(limit)

    async def get_feed_posts(
        self, *, region: Optional[str] = None, skip: int = 0, limit: int = 20
    ) -> List[Post]:
        """Get feed posts with optional region filter"""
        query = Post.all().prefetch_related('user')
        
        if region:
            query = query.filter(region=region)
        
        return await query.order_by('-created_at').offset(skip).limit(limit)

    async def get_trending_posts(
        self, *, region: Optional[str] = None, hours: int = 24, limit: int = 20
    ) -> List[Post]:
        """Get trending posts based on reactions and comments in the last X hours"""
        since = datetime.utcnow() - timedelta(hours=hours)
        
        # Get posts from the last X hours
        query = Post.filter(created_at__gte=since).prefetch_related('user')
        
        if region:
            query = query.filter(region=region)
        
        posts = await query.all()
        
        # Calculate engagement score for each post
        posts_with_score = []
        for post in posts:
            reactions_count = await PostReaction.filter(post=post).count()
            comments_count = await Comment.filter(post=post).count()
            
            # Simple engagement score: reactions * 1 + comments * 2
            engagement_score = reactions_count + (comments_count * 2)
            
            posts_with_score.append((post, engagement_score))
        
        # Sort by engagement score and return top posts
        posts_with_score.sort(key=lambda x: x[1], reverse=True)
        return [post for post, _ in posts_with_score[:limit]]

    async def get_post_with_details(self, *, post_id: UUID, user_id: Optional[UUID] = None) -> Optional[Dict[str, Any]]:
        """Get post with reactions, comments count and user's reaction"""
        post = await Post.get_or_none(id=post_id).prefetch_related('user')
        if not post:
            return None
        
        # Count reactions and comments
        reactions_count = await PostReaction.filter(post=post).count()
        comments_count = await Comment.filter(post=post).count()
        
        # Get user's reaction if user_id provided
        user_reaction = None
        if user_id:
            reaction = await PostReaction.get_or_none(post=post, user_id=user_id)
            if reaction:
                user_reaction = reaction.type
        
        return {
            "post": post,
            "reactions_count": reactions_count,
            "comments_count": comments_count,
            "user_reaction": user_reaction
        }

    async def add_reaction(self, *, post_id: UUID, user_id: UUID, reaction_type: ReactionType) -> bool:
        """Add or update reaction to a post"""
        post = await Post.get_or_none(id=post_id)
        if not post:
            return False
        
        # Check if user already reacted
        existing_reaction = await PostReaction.get_or_none(post=post, user_id=user_id)
        
        if existing_reaction:
            # Update existing reaction
            existing_reaction.type = reaction_type
            await existing_reaction.save()
        else:
            # Create new reaction
            await PostReaction.create(post=post, user_id=user_id, type=reaction_type)
        
        return True

    async def remove_reaction(self, *, post_id: UUID, user_id: UUID) -> bool:
        """Remove reaction from a post"""
        reaction = await PostReaction.get_or_none(post_id=post_id, user_id=user_id)
        if reaction:
            await reaction.delete()
            return True
        return False

    async def save_post(self, *, post_id: UUID, user_id: UUID) -> bool:
        """Save a post for user"""
        post = await Post.get_or_none(id=post_id)
        if not post:
            return False
        
        # Check if already saved
        existing_save = await PostSave.get_or_none(post=post, user_id=user_id)
        if existing_save:
            return True
        
        await PostSave.create(post=post, user_id=user_id)
        return True

    async def unsave_post(self, *, post_id: UUID, user_id: UUID) -> bool:
        """Unsave a post for user"""
        save = await PostSave.get_or_none(post_id=post_id, user_id=user_id)
        if save:
            await save.delete()
            return True
        return False

    async def get_saved_posts(self, *, user_id: UUID, skip: int = 0, limit: int = 20) -> List[Post]:
        """Get user's saved posts"""
        saves = await PostSave.filter(user_id=user_id).prefetch_related('post__user').offset(skip).limit(limit)
        return [save.post for save in saves]

    async def delete_post(self, *, post_id: UUID, user_id: UUID) -> bool:
        """Delete a post (only by owner)"""
        post = await Post.get_or_none(id=post_id, user_id=user_id)
        if not post:
            return False
        
        await post.delete()
        return True


post = CRUDPost(Post)