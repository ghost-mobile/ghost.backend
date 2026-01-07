from typing import Optional, List
from uuid import UUID
from app.crud.base import CRUDBase
from app.models import Comment, Post, User
from app.schemas import CommentCreate, CommentResponse


class CRUDComment(CRUDBase[Comment, CommentCreate, CommentResponse]):
    async def create_comment(
        self, *, obj_in: CommentCreate, post_id: UUID, user: User
    ) -> Optional[Comment]:
        """Create a new comment"""
        post = await Post.get_or_none(id=post_id)
        if not post:
            return None
        
        comment_data = obj_in.model_dump()
        comment_data["post"] = post
        comment_data["user"] = user
        
        # Handle parent comment
        if comment_data.get("parent_comment_id"):
            parent_comment = await Comment.get_or_none(id=comment_data["parent_comment_id"])
            if parent_comment and parent_comment.post.id == post_id:
                comment_data["parent_comment"] = parent_comment
            else:
                # Invalid parent comment
                comment_data["parent_comment_id"] = None
        
        # Remove parent_comment_id from data as we set parent_comment directly
        comment_data.pop("parent_comment_id", None)
        
        db_comment = await Comment.create(**comment_data)
        return db_comment

    async def get_comments_by_post(
        self, *, post_id: UUID, skip: int = 0, limit: int = 50
    ) -> List[Comment]:
        """Get comments for a post (only top-level comments)"""
        return await Comment.filter(
            post_id=post_id, 
            parent_comment__isnull=True
        ).prefetch_related('user').order_by('-created_at').offset(skip).limit(limit)

    async def get_comment_replies(
        self, *, comment_id: UUID, skip: int = 0, limit: int = 20
    ) -> List[Comment]:
        """Get replies to a comment"""
        return await Comment.filter(
            parent_comment_id=comment_id
        ).prefetch_related('user').order_by('created_at').offset(skip).limit(limit)

    async def get_comment_with_details(self, *, comment_id: UUID) -> Optional[dict]:
        """Get comment with reply count"""
        comment = await Comment.get_or_none(id=comment_id).prefetch_related('user')
        if not comment:
            return None
        
        replies_count = await Comment.filter(parent_comment=comment).count()
        
        return {
            "comment": comment,
            "replies_count": replies_count
        }

    async def delete_comment(self, *, comment_id: UUID, user_id: UUID) -> bool:
        """Delete a comment (only by owner)"""
        comment = await Comment.get_or_none(id=comment_id, user_id=user_id)
        if not comment:
            return False
        
        # Delete all replies first
        await Comment.filter(parent_comment=comment).delete()
        
        # Delete the comment
        await comment.delete()
        return True

    async def get_user_comments(
        self, *, user_id: UUID, skip: int = 0, limit: int = 20
    ) -> List[Comment]:
        """Get comments by user"""
        return await Comment.filter(user_id=user_id).prefetch_related('user', 'post').order_by('-created_at').offset(skip).limit(limit)


comment = CRUDComment(Comment)