from fastapi import APIRouter, HTTPException, Query, Depends
from typing import List, Optional
from uuid import UUID
from datetime import datetime
from app.schemas import PostCreate, PostResponse, ReactionCreate
from app.services.post_service import PostService
from app.services.user_service import UserService
from app.models import ReactionType

router = APIRouter(prefix="/posts", tags=["posts"])


@router.post("/", response_model=dict)
async def create_post(post_data: PostCreate, user_id: UUID = Query(..., description="ID de l'utilisateur")):
    """Crée un nouveau post"""
    try:
        # Validation des données d'entrée
        if not post_data.content or len(post_data.content.strip()) == 0:
            raise HTTPException(status_code=422, detail="Le contenu du post ne peut pas être vide")
        
        if not post_data.region or len(post_data.region.strip()) < 2:
            raise HTTPException(status_code=422, detail="La région doit contenir au moins 2 caractères")
        
        # Vérifier que l'utilisateur existe
        user = await UserService.get_user_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
        
        # Log pour debug
        print(f"🔍 Création de post pour l'utilisateur: {user.alias} (ID: {user.id})")
        
        post = await PostService.create_post(user_id, post_data)
        post_with_stats = await PostService.get_post_by_id(post.id, user_id)
        
        # Log pour vérifier l'utilisateur du post créé
        print(f"✅ Post créé avec l'utilisateur: {post_with_stats['post'].user.alias}")
        
        return {
            "id": str(post_with_stats["post"].id),
            "type": post_with_stats["post"].type,
            "content": post_with_stats["post"].content,
            "media_url": post_with_stats["post"].media_url,
            "region": post_with_stats["post"].region,
            "created_at": post_with_stats["post"].created_at,
            "reactions_count": post_with_stats["reactions_count"],
            "comments_count": post_with_stats["comments_count"],
            "user_reaction": post_with_stats["user_reaction"],
            "user": {
                "id": str(post_with_stats["post"].user.id),
                "alias": post_with_stats["post"].user.alias,
                "avatar": post_with_stats["post"].user.avatar,
                "region": post_with_stats["post"].user.region,
                "created_at": post_with_stats["post"].user.created_at
            }
        }
    except ValueError as e:
        raise HTTPException(status_code=422, detail=f"Erreur de validation: {str(e)}")
    except Exception as e:
        print(f"❌ Erreur lors de la création du post: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Erreur serveur: {str(e)}")


@router.get("/feed")
async def get_feed(
    region: str = Query(..., description="Région pour filtrer les posts"),
    user_id: Optional[UUID] = Query(None, description="ID de l'utilisateur pour les réactions"),
    limit: int = Query(20, ge=1, le=50),
    offset: int = Query(0, ge=0)
):
    """Récupère le feed des posts pour une région"""
    try:
        posts = await PostService.get_feed(region, user_id, limit, offset)
        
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
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/feed/debug")
async def get_feed_debug(
    region: str = Query(..., description="Région pour filtrer les posts"),
    user_id: Optional[UUID] = Query(None, description="ID de l'utilisateur pour les réactions"),
    limit: int = Query(10, ge=1, le=20)
):
    """Récupère le feed avec les détails de scoring pour debug - ALGORITHME VISIBLE"""
    try:
        posts = await PostService.get_feed(region, user_id, limit, 0)
        
        return {
            "algorithm_status": "✅ ALGORITHME FACEBOOK-LIKE ACTIF",
            "ranking_weights": {
                "engagement": "40%",
                "freshness": "20%", 
                "content_type": "15%",
                "momentum": "15%",
                "length": "5%",
                "diversity": "5%"
            },
            "posts": [
                {
                    "id": str(post_data["post"].id),
                    "content": post_data["post"].content[:50] + "..." if len(post_data["post"].content) > 50 else post_data["post"].content,
                    "type": post_data["post"].type,
                    "created_at": post_data["post"].created_at,
                    "user_alias": post_data["post"].user.alias,
                    "reactions_count": post_data["reactions_count"],
                    "comments_count": post_data["comments_count"],
                    "🎯_final_score": round(post_data.get("ranking_score", 0), 2),
                    "💬_engagement_score": round(post_data.get("engagement_score", 0), 2),
                    "⏰_freshness_score": round(post_data.get("freshness_score", 0), 2),
                    "age_hours": round((post_data["post"].created_at - post_data["post"].created_at).total_seconds() / 3600, 1) if hasattr(post_data["post"], 'created_at') else 0
                }
                for post_data in posts
            ],
            "total_posts_analyzed": len(posts),
            "sorting": "Par score d'intelligence décroissant"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/trending")
async def get_trending_posts(
    region: str = Query(..., description="Région pour filtrer les posts"),
    user_id: Optional[UUID] = Query(None, description="ID de l'utilisateur pour les réactions"),
    limit: int = Query(10, ge=1, le=20)
):
    """Récupère les posts tendance pour une région"""
    try:
        posts = await PostService.get_trending_posts(region, user_id, limit)
        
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
                    "user": {
                        "id": str(post_data["post"].user.id),
                        "alias": post_data["post"].user.alias,
                        "avatar": post_data["post"].user.avatar,
                        "region": post_data["post"].user.region,
                        "created_at": post_data["post"].user.created_at
                    }
                }
                for post_data in posts
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{post_id}")
async def get_post(post_id: UUID, user_id: Optional[UUID] = Query(None)):
    """Récupère un post par son ID"""
    post_data = await PostService.get_post_by_id(post_id, user_id)
    if not post_data:
        raise HTTPException(status_code=404, detail="Post non trouvé")
    
    return {
        "id": str(post_data["post"].id),
        "type": post_data["post"].type,
        "content": post_data["post"].content,
        "media_url": post_data["post"].media_url,
        "region": post_data["post"].region,
        "created_at": post_data["post"].created_at,
        "reactions_count": post_data["reactions_count"],
        "comments_count": post_data["comments_count"],
        "user_reaction": post_data["user_reaction"],
        "user": {
            "id": str(post_data["post"].user.id),
            "alias": post_data["post"].user.alias,
            "avatar": post_data["post"].user.avatar,
            "region": post_data["post"].user.region,
            "created_at": post_data["post"].user.created_at
        }
    }


@router.put("/{post_id}")
async def update_post(post_id: UUID, post_data: PostCreate, user_id: UUID = Query(..., description="ID de l'utilisateur")):
    """Met à jour un post existant"""
    try:
        # Vérifier que l'utilisateur existe
        user = await UserService.get_user_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
        
        # Vérifier que le post existe et appartient à l'utilisateur
        existing_post_data = await PostService.get_post_by_id(post_id)
        if not existing_post_data:
            raise HTTPException(status_code=404, detail="Post non trouvé")
        
        if existing_post_data["post"].user.id != user_id:
            raise HTTPException(status_code=403, detail="Vous ne pouvez modifier que vos propres posts")
        
        updated_post = await PostService.update_post(post_id, post_data)
        post_with_stats = await PostService.get_post_by_id(updated_post.id, user_id)
        
        return {
            "id": str(post_with_stats["post"].id),
            "type": post_with_stats["post"].type,
            "content": post_with_stats["post"].content,
            "media_url": post_with_stats["post"].media_url,
            "region": post_with_stats["post"].region,
            "created_at": post_with_stats["post"].created_at,
            "reactions_count": post_with_stats["reactions_count"],
            "comments_count": post_with_stats["comments_count"],
            "user_reaction": post_with_stats["user_reaction"],
            "user": {
                "id": str(post_with_stats["post"].user.id),
                "alias": post_with_stats["post"].user.alias,
                "avatar": post_with_stats["post"].user.avatar,
                "region": post_with_stats["post"].user.region,
                "created_at": post_with_stats["post"].user.created_at
            }
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{post_id}")
async def delete_post(post_id: UUID, user_id: UUID = Query(..., description="ID de l'utilisateur")):
    """Supprime un post"""
    try:
        # Vérifier que l'utilisateur existe
        user = await UserService.get_user_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
        
        # Vérifier que le post existe et appartient à l'utilisateur
        existing_post_data = await PostService.get_post_by_id(post_id)
        if not existing_post_data:
            raise HTTPException(status_code=404, detail="Post non trouvé")
        
        if existing_post_data["post"].user.id != user_id:
            raise HTTPException(status_code=403, detail="Vous ne pouvez supprimer que vos propres posts")
        
        success = await PostService.delete_post(post_id)
        
        return {
            "success": success,
            "message": "Post supprimé avec succès"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/{post_id}/reactions")
async def react_to_post(post_id: UUID, reaction_data: ReactionCreate, user_id: UUID = Query(...)):
    """Ajoute ou met à jour une réaction sur un post"""
    try:
        # Vérifier que l'utilisateur existe
        user = await UserService.get_user_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
        
        # Vérifier que le post existe
        post_data = await PostService.get_post_by_id(post_id)
        if not post_data:
            raise HTTPException(status_code=404, detail="Post non trouvé")
        
        success = await PostService.react_to_post(user_id, post_id, reaction_data.type)
        
        # Récupérer les stats mises à jour
        updated_post = await PostService.get_post_by_id(post_id, user_id)
        
        return {
            "success": success,
            "action": "added" if success else "removed",
            "reactions_count": updated_post["reactions_count"],
            "user_reaction": updated_post["user_reaction"]
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/performance/stats")
async def get_performance_stats():
    """Récupère les statistiques de performance pour le monitoring multi-utilisateurs"""
    try:
        from app.services.ranking_service import RankingService
        
        stats = RankingService.get_cache_stats()
        
        return {
            "ranking_service": stats,
            "recommendations": {
                "cache_hit_rate": "Optimal > 80%",
                "concurrent_calculations": "Surveiller si > 10 simultanés",
                "cache_size": "Nettoyer si > 1000 entrées"
            },
            "multi_user_status": {
                "cache_efficiency": "Excellent" if float(stats['cache_hit_rate'].replace('%', '')) > 80 else "À améliorer",
                "concurrency_handling": "OK" if stats['concurrent_calculations'] < 10 else "Charge élevée"
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur stats: {str(e)}")


@router.post("/performance/reset-cache")
async def reset_performance_cache():
    """Remet à zéro le cache et les statistiques (utile pour les tests)"""
    try:
        from app.services.ranking_service import RankingService
        
        RankingService.clear_cache()
        RankingService.reset_stats()
        
        return {
            "success": True,
            "message": "Cache et statistiques remis à zéro",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur reset: {str(e)}")


@router.post("/{post_id}/save")
async def save_post(post_id: UUID, user_id: UUID = Query(...)):
    """Enregistre un post dans les favoris de l'utilisateur"""
    try:
        # Vérifier que l'utilisateur existe
        user = await UserService.get_user_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
        
        # Vérifier que le post existe
        post_data = await PostService.get_post_by_id(post_id)
        if not post_data:
            raise HTTPException(status_code=404, detail="Post non trouvé")
        
        # Vérifier si le post est déjà sauvegardé
        from app.models import PostSave
        existing_save = await PostSave.filter(user_id=user_id, post_id=post_id).first()
        
        if existing_save:
            return {
                "success": True,
                "message": "Post déjà enregistré"
            }
        
        # Créer une nouvelle sauvegarde
        await PostSave.create(user_id=user_id, post_id=post_id)
        
        return {
            "success": True,
            "message": "Post enregistré avec succès"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{post_id}/save")
async def unsave_post(post_id: UUID, user_id: UUID = Query(...)):
    """Retire un post des favoris de l'utilisateur"""
    try:
        # Vérifier que l'utilisateur existe
        user = await UserService.get_user_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
        
        # Supprimer la sauvegarde si elle existe
        from app.models import PostSave
        deleted_count = await PostSave.filter(user_id=user_id, post_id=post_id).delete()
        
        if deleted_count == 0:
            return {
                "success": True,
                "message": "Post n'était pas dans les favoris"
            }
        
        return {
            "success": True,
            "message": "Post retiré des favoris"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/{post_id}/report")
async def report_post(post_id: UUID, report_data: dict, user_id: UUID = Query(...)):
    """Signale un post"""
    try:
        # Vérifier que l'utilisateur existe
        user = await UserService.get_user_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
        
        # Vérifier que le post existe
        post_data = await PostService.get_post_by_id(post_id)
        if not post_data:
            raise HTTPException(status_code=404, detail="Post non trouvé")
        
        reason = report_data.get("reason", "Non spécifié")
        
        # TODO: Implémenter la logique de signalement
        # Pour l'instant, on simule le succès
        print(f"📢 Post {post_id} signalé par {user.alias} pour: {reason}")
        
        return {
            "success": True,
            "message": "Signalement envoyé avec succès"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/{post_id}/notifications")
async def toggle_post_notifications(post_id: UUID, user_id: UUID = Query(...)):
    """Active/désactive les notifications pour un post"""
    try:
        # Vérifier que l'utilisateur existe
        user = await UserService.get_user_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
        
        # Vérifier que le post existe
        post_data = await PostService.get_post_by_id(post_id)
        if not post_data:
            raise HTTPException(status_code=404, detail="Post non trouvé")
        
        # TODO: Implémenter la logique de notifications
        # Pour l'instant, on simule l'activation/désactivation
        enabled = True  # Simuler l'état
        
        return {
            "success": True,
            "enabled": enabled,
            "message": f"Notifications {'activées' if enabled else 'désactivées'}"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/user/{user_id}")
async def get_user_posts(
    user_id: UUID,
    limit: int = Query(20, ge=1, le=50),
    offset: int = Query(0, ge=0)
):
    """Récupère tous les posts d'un utilisateur"""
    try:
        # Vérifier que l'utilisateur existe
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
                    "user_reaction": post_data["user_reaction"],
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
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))