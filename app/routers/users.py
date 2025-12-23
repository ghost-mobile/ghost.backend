from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List
from uuid import UUID
from app.schemas import UserCreate, UserResponse, UserStats
from app.services.user_service import UserService
from app.services.post_service import PostService
from app.models import User, Post, PostReaction, Comment, PostSave

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/", response_model=UserResponse)
async def create_user(user_data: UserCreate):
    """Crée un nouvel utilisateur anonyme"""
    try:
        user = await UserService.create_user(user_data)
        return UserResponse.from_orm(user)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: UUID):
    """Récupère les informations d'un utilisateur"""
    user = await UserService.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    
    return UserResponse.from_orm(user)


@router.put("/{user_id}/avatar", response_model=UserResponse)
async def regenerate_avatar(user_id: UUID):
    """Génère un nouvel avatar pour l'utilisateur"""
    user = await UserService.update_user_avatar(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    
    return UserResponse.from_orm(user)


@router.put("/{user_id}/alias", response_model=UserResponse)
async def regenerate_alias(user_id: UUID):
    """Génère un nouvel alias pour l'utilisateur"""
    user = await UserService.update_user_alias(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    
    return UserResponse.from_orm(user)


@router.get("/{user_id}/stats", response_model=UserStats)
async def get_user_stats(user_id: UUID):
    """Récupère les statistiques d'un utilisateur"""
    user = await UserService.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    
    # Compter les posts
    posts_count = await Post.filter(user_id=user_id).count()
    
    # Compter les réactions reçues
    user_posts = await Post.filter(user_id=user_id)
    reactions_received = 0
    comments_received = 0
    
    for post in user_posts:
        reactions_received += await PostReaction.filter(post=post).count()
        comments_received += await Comment.filter(post=post).count()
    
    return UserStats(
        posts_count=posts_count,
        reactions_received=reactions_received,
        comments_received=comments_received
    )


@router.post("/{target_user_id}/follow")
async def follow_user(target_user_id: UUID, user_id: UUID = Query(...)):
    """Suit un utilisateur"""
    try:
        # Vérifier que les utilisateurs existent
        user = await UserService.get_user_by_id(user_id)
        target_user = await UserService.get_user_by_id(target_user_id)
        
        if not user:
            raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
        if not target_user:
            raise HTTPException(status_code=404, detail="Utilisateur cible non trouvé")
        
        if user_id == target_user_id:
            raise HTTPException(status_code=400, detail="Vous ne pouvez pas vous suivre vous-même")
        
        # TODO: Implémenter la logique de suivi
        # Pour l'instant, on simule le succès
        print(f"👥 {user.alias} suit maintenant {target_user.alias}")
        
        return {
            "success": True,
            "message": f"Vous suivez maintenant {target_user.alias}"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{target_user_id}/follow")
async def unfollow_user(target_user_id: UUID, user_id: UUID = Query(...)):
    """Arrête de suivre un utilisateur"""
    try:
        # Vérifier que les utilisateurs existent
        user = await UserService.get_user_by_id(user_id)
        target_user = await UserService.get_user_by_id(target_user_id)
        
        if not user:
            raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
        if not target_user:
            raise HTTPException(status_code=404, detail="Utilisateur cible non trouvé")
        
        # TODO: Implémenter la logique de désabonnement
        # Pour l'instant, on simule le succès
        print(f"👥 {user.alias} ne suit plus {target_user.alias}")
        
        return {
            "success": True,
            "message": f"Vous ne suivez plus {target_user.alias}"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/{target_user_id}/block")
async def block_user(target_user_id: UUID, user_id: UUID = Query(...)):
    """Bloque un utilisateur"""
    try:
        # Vérifier que les utilisateurs existent
        user = await UserService.get_user_by_id(user_id)
        target_user = await UserService.get_user_by_id(target_user_id)
        
        if not user:
            raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
        if not target_user:
            raise HTTPException(status_code=404, detail="Utilisateur cible non trouvé")
        
        if user_id == target_user_id:
            raise HTTPException(status_code=400, detail="Vous ne pouvez pas vous bloquer vous-même")
        
        # TODO: Implémenter la logique de blocage
        # Pour l'instant, on simule le succès
        print(f"🚫 {user.alias} a bloqué {target_user.alias}")
        
        return {
            "success": True,
            "message": f"Vous avez bloqué {target_user.alias}"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{target_user_id}/block")
async def unblock_user(target_user_id: UUID, user_id: UUID = Query(...)):
    """Débloque un utilisateur"""
    try:
        # Vérifier que les utilisateurs existent
        user = await UserService.get_user_by_id(user_id)
        target_user = await UserService.get_user_by_id(target_user_id)
        
        if not user:
            raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
        if not target_user:
            raise HTTPException(status_code=404, detail="Utilisateur cible non trouvé")
        
        # TODO: Implémenter la logique de déblocage
        # Pour l'instant, on simule le succès
        print(f"✅ {user.alias} a débloqué {target_user.alias}")
        
        return {
            "success": True,
            "message": f"Vous avez débloqué {target_user.alias}"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{user_id}/posts")
async def get_user_posts(user_id: UUID, limit: int = 20, offset: int = 0):
    """Récupère les posts d'un utilisateur"""
    user = await UserService.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    
    posts = await PostService.get_user_posts(user_id, limit, offset)
    
    return {
        "posts": [
            {
                "id": str(post_data["post"].id),
                "type": post_data["post"].type,
                "content": post_data["post"].content,
                "media_url": post_data["post"].media_url,
                "region": post_data["post"].region,
                "created_at": post_data["post"].created_at,
                "reactions_count": post_data["reactions_count"],
                "comments_count": post_data["comments_count"],
                "user": {
                    "id": str(post_data["post"].user.id),
                    "alias": post_data["post"].user.alias,
                    "avatar": post_data["post"].user.avatar,
                    "region": post_data["post"].user.region,
                    "created_at": post_data["post"].user.created_at
                }
            }
            for post_data in posts
        ],
        "has_more": len(posts) == limit
    }

@router.get("/{user_id}/saved-posts")
async def get_user_saved_posts(user_id: UUID, limit: int = 20, offset: int = 0):
    """Récupère les posts sauvegardés par un utilisateur"""
    user = await UserService.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    
    try:
        # Récupérer les posts sauvegardés depuis la table PostSave
        
        # Récupérer les IDs des posts sauvegardés avec pagination
        saved_post_relations = await PostSave.filter(user_id=user_id).offset(offset).limit(limit).prefetch_related('post', 'post__user')
        
        posts_data = []
        for saved_relation in saved_post_relations:
            post = saved_relation.post
            
            # Compter les réactions et commentaires
            reactions_count = await PostReaction.filter(post=post).count()
            comments_count = await Comment.filter(post=post).count()
            
            # Vérifier si l'utilisateur a réagi à ce post
            user_reaction = await PostReaction.filter(post=post, user_id=user_id).first()
            user_reaction_type = user_reaction.type if user_reaction else None
            
            posts_data.append({
                "post": post,
                "reactions_count": reactions_count,
                "comments_count": comments_count,
                "user_reaction": user_reaction_type,
                "is_saved": True  # Toujours True pour les posts sauvegardés
            })
        
        return {
            "posts": [
                {
                    "id": str(post_data["post"].id),
                    "type": post_data["post"].type,
                    "content": post_data["post"].content,
                    "media_url": post_data["post"].media_url,
                    "region": post_data["post"].region,
                    "created_at": post_data["post"].created_at,
                    "reactions_count": post_data["reactions_count"],
                    "comments_count": post_data["comments_count"],
                    "user_reaction": post_data["user_reaction"],
                    "is_saved": post_data["is_saved"],
                    "user": {
                        "id": str(post_data["post"].user.id),
                        "alias": post_data["post"].user.alias,
                        "avatar": post_data["post"].user.avatar,
                        "region": post_data["post"].user.region,
                        "created_at": post_data["post"].user.created_at
                    }
                }
                for post_data in posts_data
            ],
            "has_more": len(saved_post_relations) == limit
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))