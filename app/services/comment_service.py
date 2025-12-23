from typing import List, Optional, Dict, Any
from uuid import UUID
from app.models import Comment, Post, User
from app.schemas import CommentCreate


class CommentService:
    @staticmethod
    async def create_comment(user_id: UUID, post_id: UUID, comment_data: CommentCreate) -> Comment:
        """Crée un nouveau commentaire"""
        user = await User.get(id=user_id)
        post = await Post.get(id=post_id)
        
        parent_comment = None
        if comment_data.parent_comment_id:
            parent_comment = await Comment.get(id=comment_data.parent_comment_id)
        
        comment = await Comment.create(
            user=user,
            post=post,
            parent_comment=parent_comment,
            text=comment_data.text
        )
        
        return comment

    @staticmethod
    async def get_post_comments(
        post_id: UUID, 
        limit: int = 20, 
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """Récupère les commentaires d'un post (seulement les commentaires principaux)"""
        # Récupérer tous les commentaires du post et filtrer ceux sans parent
        all_comments = await Comment.filter(
            post_id=post_id
        ).prefetch_related('user').order_by('-created_at')
        
        # Filtrer les commentaires principaux (sans parent)
        main_comments = [c for c in all_comments if c.parent_comment_id is None]
        
        # Appliquer pagination
        paginated_comments = main_comments[offset:offset + limit]
        
        comments_with_replies = []
        for comment in paginated_comments:
            # Compter les réponses
            replies_count = await Comment.filter(parent_comment=comment).count()
            
            comments_with_replies.append({
                "comment": comment,
                "replies_count": replies_count
            })
        
        return comments_with_replies

    @staticmethod
    async def get_comment_replies(
        comment_id: UUID, 
        limit: int = 10, 
        offset: int = 0
    ) -> List[Comment]:
        """Récupère les réponses à un commentaire"""
        replies = await Comment.filter(
            parent_comment_id=comment_id
        ).prefetch_related('user').offset(offset).limit(limit)
        
        return replies

    @staticmethod
    async def delete_comment(comment_id: UUID, user_id: UUID) -> bool:
        """Supprime un commentaire (seulement par son auteur)"""
        comment = await Comment.get_or_none(id=comment_id, user_id=user_id)
        if not comment:
            return False
        
        await comment.delete()
        return True

    @staticmethod
    async def get_user_comments(user_id: UUID, limit: int = 20, offset: int = 0) -> List[Comment]:
        """Récupère les commentaires d'un utilisateur"""
        comments = await Comment.filter(
            user_id=user_id
        ).prefetch_related('user', 'post').offset(offset).limit(limit)
        
        return comments