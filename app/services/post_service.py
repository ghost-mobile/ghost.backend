from typing import List, Optional, Dict, Any
from uuid import UUID
from datetime import datetime, timedelta
from app.models import Post, User, PostReaction, Comment, ReactionType
from app.schemas import PostCreate, PostResponse, FeedResponse
from tortoise.expressions import Q
from tortoise.functions import Count


class PostService:
    @staticmethod
    async def create_post(user_id: UUID, post_data: PostCreate) -> Post:
        """Crée un nouveau post"""
        try:
            user = await User.get(id=user_id)
            print(f"🔍 Utilisateur trouvé pour création de post: {user.alias} (ID: {user.id})")
        except Exception as e:
            print(f"❌ Utilisateur non trouvé: {user_id} - {str(e)}")
            raise ValueError(f"Utilisateur avec l'ID {user_id} non trouvé")
        
        try:
            post = await Post.create(
                user=user,
                type=post_data.type,
                content=post_data.content.strip(),
                media_url=post_data.media_url,
                region=post_data.region.strip()
            )
            print(f"✅ Post créé avec succès: ID {post.id} par {user.alias}")
            return post
        except Exception as e:
            print(f"❌ Erreur création post: {str(e)}")
            raise ValueError(f"Erreur lors de la création du post: {str(e)}")

    @staticmethod
    async def get_post_by_id(post_id: UUID, user_id: Optional[UUID] = None) -> Optional[Dict[str, Any]]:
        """Récupère un post par son ID avec les statistiques"""
        post = await Post.get_or_none(id=post_id).prefetch_related('user')
        if not post:
            return None
        
        # Compter les réactions et commentaires
        reactions_count = await PostReaction.filter(post=post).count()
        comments_count = await Comment.filter(post=post).count()
        
        # Vérifier la réaction de l'utilisateur actuel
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

    @staticmethod
    async def get_feed(
        region: str, 
        user_id: Optional[UUID] = None,
        limit: int = 20, 
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """Récupère le feed des posts pour une région avec algorithme intelligent"""
        from datetime import datetime, timedelta
        
        # Algorithme de feed intelligent (comme Facebook)
        # 1. Posts récents (dernières 24h) triés par engagement
        # 2. Posts plus anciens triés par date
        
        # S'assurer que datetime est naive pour éviter les conflits
        now = datetime.now()
        if hasattr(now, 'tzinfo') and now.tzinfo is not None:
            now = now.replace(tzinfo=None)
        recent_threshold = now - timedelta(hours=24)
        
        # Posts récents avec score d'engagement
        recent_posts_query = """
            SELECT p.*, u.alias, u.avatar, u.region as user_region, u.created_at as user_created_at,
                   (COALESCE(reaction_count, 0) * 2 + COALESCE(comment_count, 0) * 3) as engagement_score
            FROM post p
            LEFT JOIN "user" u ON p.user_id = u.id
            LEFT JOIN (
                SELECT post_id, COUNT(*) as reaction_count 
                FROM postreaction 
                GROUP BY post_id
            ) r ON p.id = r.post_id
            LEFT JOIN (
                SELECT post_id, COUNT(*) as comment_count 
                FROM comment 
                GROUP BY post_id
            ) c ON p.id = c.post_id
            WHERE p.region = $1 AND p.created_at >= $2
            ORDER BY engagement_score DESC, p.created_at DESC
            LIMIT $3 OFFSET $4
        """
        
        # Posts plus anciens triés par date
        older_posts_query = """
            SELECT p.*, u.alias, u.avatar, u.region as user_region, u.created_at as user_created_at
            FROM post p
            LEFT JOIN "user" u ON p.user_id = u.id
            WHERE p.region = $1 AND p.created_at < $2
            ORDER BY p.created_at DESC
            LIMIT $3 OFFSET $4
        """
        
        # ALGORITHME INTELLIGENT : Utiliser le service de ranking complet
        from app.services.ranking_service import RankingService
        
        # FORCE REFRESH : Vider le cache pour garantir un nouveau calcul
        if offset == 0:  # Premier appel = refresh
            RankingService.clear_cache()
            print(f"🔄 Cache ranking vidé pour refresh - Région: {region}")
        
        # Récupérer TOUS les posts de la région pour l'algorithme
        all_posts = await Post.filter(region=region).prefetch_related('user').order_by('-created_at')
        
        if not all_posts:
            return []
        
        # APPLIQUER L'ALGORITHME DE RANKING FACEBOOK-LIKE
        scored_posts = await RankingService.rank_posts(all_posts, user_id)
        
        # Appliquer la pagination sur les posts classés par intelligence
        paginated_posts = scored_posts[offset:offset + limit]
        paginated_posts = scored_posts[offset:offset + limit]
        
        # Construire la réponse avec les données de ranking
        feed_posts = []
        for post_item in paginated_posts:
            post = post_item['post']
            score_data = post_item['score_data']
            
            # Vérifier la réaction de l'utilisateur actuel
            user_reaction = None
            if user_id:
                reaction = await PostReaction.get_or_none(post=post, user_id=user_id)
                if reaction:
                    user_reaction = reaction.type
            
            feed_posts.append({
                "post": post,
                "reactions_count": score_data['reactions_count'],
                "comments_count": score_data['comments_count'],
                "user_reaction": user_reaction,
                # Données de debug pour l'algorithme (optionnel)
                "ranking_score": score_data['final_score'],
                "engagement_score": score_data['engagement_score'],
                "freshness_score": score_data['freshness_score']
            })
        
        return feed_posts

    @staticmethod
    async def get_trending_posts(
        region: str, 
        user_id: Optional[UUID] = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Récupère les posts tendance (plus de réactions dans les dernières 24h)"""
        # Posts des dernières 24h avec le plus de réactions
        since = datetime.now() - timedelta(hours=24)
        
        # Requête complexe pour obtenir les posts avec le plus de réactions
        posts = await Post.filter(
            region=region,
            created_at__gte=since
        ).prefetch_related('user').annotate(
            reactions_count=Count('reactions')
        ).order_by('-reactions_count').limit(limit)
        
        trending_posts = []
        for post in posts:
            reactions_count = await PostReaction.filter(post=post).count()
            comments_count = await Comment.filter(post=post).count()
            
            user_reaction = None
            if user_id:
                reaction = await PostReaction.get_or_none(post=post, user_id=user_id)
                if reaction:
                    user_reaction = reaction.type
            
            trending_posts.append({
                "post": post,
                "reactions_count": reactions_count,
                "comments_count": comments_count,
                "user_reaction": user_reaction
            })
        
        return trending_posts

    @staticmethod
    async def react_to_post(user_id: UUID, post_id: UUID, reaction_type: ReactionType) -> bool:
        """Ajoute ou met à jour une réaction sur un post avec gestion des conflits"""
        from tortoise.transactions import in_transaction
        
        try:
            async with in_transaction() as connection:
                user = await User.get(id=user_id)
                post = await Post.get(id=post_id)
                
                # Vérifier si l'utilisateur a déjà réagi
                existing_reaction = await PostReaction.get_or_none(user=user, post=post, using_db=connection)
                
                if existing_reaction:
                    if existing_reaction.type == reaction_type:
                        # Supprimer la réaction si c'est la même
                        await existing_reaction.delete(using_db=connection)
                        return False
                    else:
                        # Mettre à jour la réaction
                        existing_reaction.type = reaction_type
                        await existing_reaction.save(using_db=connection)
                        
                        # INVALIDATION CACHE : Forcer le recalcul pour tous les utilisateurs
                        from app.services.ranking_service import RankingService
                        RankingService.invalidate_post_cache(str(post_id))
                        
                        return True
                else:
                    # Créer une nouvelle réaction
                    await PostReaction.create(user=user, post=post, type=reaction_type, using_db=connection)
                    
                    # INVALIDATION CACHE : Forcer le recalcul pour tous les utilisateurs
                    from app.services.ranking_service import RankingService
                    RankingService.invalidate_post_cache(str(post_id))
                    
                    return True
                    
        except Exception as e:
            # En cas d'erreur de contrainte unique, essayer de récupérer la réaction existante
            if "unique constraint" in str(e).lower() or "duplicate key" in str(e).lower():
                try:
                    existing_reaction = await PostReaction.get_or_none(user_id=user_id, post_id=post_id)
                    if existing_reaction:
                        if existing_reaction.type == reaction_type:
                            await existing_reaction.delete()
                            return False
                        else:
                            existing_reaction.type = reaction_type
                            await existing_reaction.save()
                            return True
                except Exception:
                    raise e
            else:
                raise e

    @staticmethod
    async def update_post(post_id: UUID, post_data: PostCreate) -> Post:
        """Met à jour un post existant"""
        try:
            post = await Post.get(id=post_id)
            
            # Mettre à jour les champs
            post.type = post_data.type
            post.content = post_data.content.strip()
            post.media_url = post_data.media_url
            post.region = post_data.region.strip()
            
            await post.save()
            return post
        except Exception as e:
            raise ValueError(f"Erreur lors de la mise à jour du post: {str(e)}")

    @staticmethod
    async def delete_post(post_id: UUID) -> bool:
        """Supprime un post et toutes ses données associées"""
        try:
            post = await Post.get(id=post_id)
            
            # Supprimer toutes les réactions du post
            await PostReaction.filter(post=post).delete()
            
            # Supprimer tous les commentaires du post
            await Comment.filter(post=post).delete()
            
            # Supprimer le post
            await post.delete()
            
            return True
        except Exception as e:
            raise ValueError(f"Erreur lors de la suppression du post: {str(e)}")

    @staticmethod
    async def get_user_posts(user_id: UUID, limit: int = 20, offset: int = 0) -> List[Dict[str, Any]]:
        """Récupère les posts d'un utilisateur"""
        posts = await Post.filter(user_id=user_id).prefetch_related('user').order_by('-created_at').offset(offset).limit(limit)
        
        user_posts = []
        for post in posts:
            reactions_count = await PostReaction.filter(post=post).count()
            comments_count = await Comment.filter(post=post).count()
            
            user_posts.append({
                "post": post,
                "reactions_count": reactions_count,
                "comments_count": comments_count,
                "user_reaction": None  # L'utilisateur ne peut pas réagir à ses propres posts
            })
        
        return user_posts