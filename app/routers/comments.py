from fastapi import APIRouter, HTTPException, Query
from typing import List
from uuid import UUID
from app.schemas import CommentCreate
from app.services.comment_service import CommentService
from app.services.user_service import UserService
from app.services.post_service import PostService

router = APIRouter(prefix="/comments", tags=["comments"])


@router.post("/")
async def create_comment(user_id: UUID, post_id: UUID, comment_data: CommentCreate):
    """Crée un nouveau commentaire"""
    try:
        # Vérifier que l'utilisateur existe
        user = await UserService.get_user_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
        
        # Vérifier que le post existe
        post_data = await PostService.get_post_by_id(post_id)
        if not post_data:
            raise HTTPException(status_code=404, detail="Post non trouvé")
        
        comment = await CommentService.create_comment(user_id, post_id, comment_data)
        
        return {
            "id": str(comment.id),
            "text": comment.text,
            "parent_comment_id": str(comment.parent_comment_id) if comment.parent_comment_id else None,
            "created_at": comment.created_at,
            "user": {
                "id": str(comment.user.id),
                "alias": comment.user.alias,
                "avatar": comment.user.avatar,
                "region": comment.user.region,
                "created_at": comment.user.created_at
            },
            "replies_count": 0
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/post/{post_id}")
async def get_post_comments(
    post_id: UUID,
    limit: int = Query(20, ge=1, le=50),
    offset: int = Query(0, ge=0)
):
    """Récupère les commentaires d'un post"""
    try:
        # Vérifier que le post existe
        post_data = await PostService.get_post_by_id(post_id)
        if not post_data:
            raise HTTPException(status_code=404, detail="Post non trouvé")
        
        comments = await CommentService.get_post_comments(post_id, limit, offset)
        
        return {
            "comments": [
                {
                    "id": str(comment_data["comment"].id),
                    "text": comment_data["comment"].text,
                    "parent_comment_id": None,
                    "created_at": comment_data["comment"].created_at,
                    "replies_count": comment_data["replies_count"],
                    "user": {
                        "id": str(comment_data["comment"].user.id),
                        "alias": comment_data["comment"].user.alias,
                        "avatar": comment_data["comment"].user.avatar,
                        "region": comment_data["comment"].user.region,
                        "created_at": comment_data["comment"].user.created_at
                    }
                }
                for comment_data in comments
            ],
            "has_more": len(comments) == limit
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{comment_id}/replies")
async def get_comment_replies(
    comment_id: UUID,
    limit: int = Query(10, ge=1, le=20),
    offset: int = Query(0, ge=0)
):
    """Récupère les réponses à un commentaire"""
    try:
        replies = await CommentService.get_comment_replies(comment_id, limit, offset)
        
        return {
            "replies": [
                {
                    "id": str(reply.id),
                    "text": reply.text,
                    "parent_comment_id": str(reply.parent_comment_id),
                    "created_at": reply.created_at,
                    "replies_count": 0,  # Les réponses n'ont pas de sous-réponses
                    "user": {
                        "id": str(reply.user.id),
                        "alias": reply.user.alias,
                        "avatar": reply.user.avatar,
                        "region": reply.user.region,
                        "created_at": reply.user.created_at
                    }
                }
                for reply in replies
            ],
            "has_more": len(replies) == limit
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{comment_id}")
async def delete_comment(comment_id: UUID, user_id: UUID):
    """Supprime un commentaire (seulement par son auteur)"""
    try:
        success = await CommentService.delete_comment(comment_id, user_id)
        if not success:
            raise HTTPException(
                status_code=404, 
                detail="Commentaire non trouvé ou vous n'êtes pas autorisé à le supprimer"
            )
        
        return {"message": "Commentaire supprimé avec succès"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


