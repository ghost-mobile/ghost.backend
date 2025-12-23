"""
Service de ranking intelligent pour les posts (algorithme Facebook-like)
OPTIMISÉ POUR LA CONCURRENCE MULTI-UTILISATEURS
"""
from typing import List, Dict, Any, Optional
from uuid import UUID
from datetime import datetime, timedelta
import random
import asyncio
import threading
from collections import defaultdict
from app.models import Post, PostReaction, Comment


class RankingService:
    """Service de calcul et cache des scores de posts - Thread-Safe"""
    
    # Cache thread-safe avec verrous
    _score_cache: Dict[str, Dict] = {}
    _cache_lock = threading.RLock()  # Verrou réentrant pour thread-safety
    _calculation_locks: Dict[str, asyncio.Lock] = defaultdict(asyncio.Lock)  # Verrous par post
    _cache_ttl = 60  # 1 minute pour les réactions en temps réel
    
    # Statistiques de performance
    _stats = {
        'cache_hits': 0,
        'cache_misses': 0,
        'concurrent_calculations': 0,
        'total_calculations': 0
    }
    
    @classmethod
    async def calculate_post_score(cls, post: Post, now: datetime = None) -> Dict[str, Any]:
        """Calcule le score d'un post selon l'algorithme Facebook-like - THREAD-SAFE"""
        if now is None:
            now = datetime.now()
        
        # S'assurer que les datetime sont compatibles (naive)
        post_created_at = post.created_at
        if hasattr(post_created_at, 'tzinfo') and post_created_at.tzinfo is not None:
            post_created_at = post_created_at.replace(tzinfo=None)
        
        if hasattr(now, 'tzinfo') and now.tzinfo is not None:
            now = now.replace(tzinfo=None)
        
        cache_key = f"score_{post.id}"
        
        # VÉRIFICATION CACHE THREAD-SAFE
        with cls._cache_lock:
            if cache_key in cls._score_cache:
                cached_data = cls._score_cache[cache_key]
                if (now - cached_data['calculated_at']).total_seconds() < cls._cache_ttl:
                    cls._stats['cache_hits'] += 1
                    return cached_data
            
            cls._stats['cache_misses'] += 1
        
        # VERROU PAR POST : Éviter les calculs redondants simultanés
        post_lock = cls._calculation_locks[cache_key]
        
        async with post_lock:
            # Double-check après acquisition du verrou
            with cls._cache_lock:
                if cache_key in cls._score_cache:
                    cached_data = cls._score_cache[cache_key]
                    if (now - cached_data['calculated_at']).total_seconds() < cls._cache_ttl:
                        return cached_data
            
            cls._stats['concurrent_calculations'] += 1
        
            # OPTIMISATION : Calculer les métriques en parallèle
            reactions_task = PostReaction.filter(post=post).count()
            comments_task = Comment.filter(post=post).count()
            
            reactions_count, comments_count = await asyncio.gather(
                reactions_task, 
                comments_task
            )
        
        # Âge du post en heures
        age_hours = (now - post_created_at).total_seconds() / 3600
        
        # 1. Score d'engagement (interactions)
        engagement_score = reactions_count * 2 + comments_count * 3
        
        # 2. Score de fraîcheur (décroît avec le temps)
        if age_hours <= 1:
            freshness_score = 100  # Posts très récents
        elif age_hours <= 6:
            freshness_score = 80 - (age_hours - 1) * 10  # Décroissance lente
        elif age_hours <= 24:
            freshness_score = 30 - (age_hours - 6) * 1.5  # Décroissance moyenne
        else:
            freshness_score = max(0, 10 - (age_hours - 24) * 0.5)  # Décroissance lente
        
        # 3. Score de type de contenu
        if post.type == 'video':
            content_score = 30  # Vidéos prioritaires
        elif post.media_url:
            content_score = 20  # Images
        else:
            content_score = 10  # Texte seul
        
        # 4. Score de longueur de contenu (contenu plus long = plus engageant)
        content_length = len(post.content) if post.content else 0
        if content_length > 200:
            length_score = 15
        elif content_length > 100:
            length_score = 10
        elif content_length > 50:
            length_score = 5
        else:
            length_score = 0
        
        # 5. Score de diversité (aléatoire pour éviter la monotonie)
        diversity_score = random.randint(0, 15)
        
        # 6. Score de momentum (posts qui gagnent en engagement)
        # Simulé pour l'instant (en production, comparer avec les stats précédentes)
        momentum_score = min(engagement_score * 0.1, 10)
        
        # Score final pondéré (algorithme Facebook-like)
        final_score = (
            engagement_score * 0.40 +      # 40% engagement (priorité absolue)
            freshness_score * 0.20 +       # 20% fraîcheur
            content_score * 0.15 +         # 15% type de contenu
            momentum_score * 0.15 +        # 15% momentum (trending)
            length_score * 0.05 +          # 5% longueur
            diversity_score * 0.05         # 5% diversité
        )
        
        # Bonus pour les posts avec beaucoup d'engagement récent
        if age_hours <= 2 and engagement_score > 5:
            final_score *= 1.2  # Boost de 20%
        
        result = {
            'post_id': str(post.id),
            'final_score': final_score,
            'engagement_score': engagement_score,
            'freshness_score': freshness_score,
            'content_score': content_score,
            'length_score': length_score,
            'momentum_score': momentum_score,
            'diversity_score': diversity_score,
            'reactions_count': reactions_count,
            'comments_count': comments_count,
            'age_hours': age_hours,
            'calculated_at': now
        }
        
        # MISE EN CACHE THREAD-SAFE
        with cls._cache_lock:
            cls._score_cache[cache_key] = result
            cls._stats['total_calculations'] += 1
        
        return result
    
    @classmethod
    async def rank_posts(cls, posts: List[Post], user_id: Optional[UUID] = None) -> List[Dict[str, Any]]:
        """Classe les posts selon l'algorithme de ranking"""
        now = datetime.now()
        
        # Calculer les scores en parallèle pour de meilleures performances
        tasks = [cls.calculate_post_score(post, now) for post in posts]
        scores = await asyncio.gather(*tasks)
        
        # Combiner posts et scores
        scored_posts = []
        for post, score_data in zip(posts, scores):
            scored_posts.append({
                'post': post,
                'score_data': score_data,
                'final_score': score_data['final_score']
            })
        
        # Trier par score décroissant
        scored_posts.sort(key=lambda x: x['final_score'], reverse=True)
        
        # Appliquer une légère randomisation pour les posts avec des scores similaires
        # (évite que l'ordre soit trop prévisible)
        cls._apply_score_jitter(scored_posts)
        
        return scored_posts
    
    @classmethod
    def _apply_score_jitter(cls, scored_posts: List[Dict], jitter_threshold: float = 5.0):
        """Applique une légère randomisation aux posts avec des scores similaires"""
        i = 0
        while i < len(scored_posts):
            # Trouver un groupe de posts avec des scores similaires
            group_end = i
            base_score = scored_posts[i]['final_score']
            
            while (group_end < len(scored_posts) and 
                   abs(scored_posts[group_end]['final_score'] - base_score) <= jitter_threshold):
                group_end += 1
            
            # Si le groupe a plus d'un élément, le mélanger légèrement
            if group_end - i > 1:
                group = scored_posts[i:group_end]
                random.shuffle(group)
                scored_posts[i:group_end] = group
            
            i = group_end
    
    @classmethod
    def clear_cache(cls):
        """Vide le cache des scores"""
        cls._score_cache.clear()
    
    @classmethod
    def invalidate_post_cache(cls, post_id: str):
        """Invalide le cache d'un post spécifique (pour les réactions en temps réel)"""
        cache_key = f"score_{post_id}"
        with cls._cache_lock:
            if cache_key in cls._score_cache:
                del cls._score_cache[cache_key]
                print(f"🗑️ Cache invalidé pour le post: {post_id[:8]}")
    
    @classmethod
    def invalidate_posts_cache(cls, post_ids: List[str]):
        """Invalide le cache de plusieurs posts"""
        with cls._cache_lock:
            for post_id in post_ids:
                cache_key = f"score_{post_id}"
                if cache_key in cls._score_cache:
                    del cls._score_cache[cache_key]
            print(f"🗑️ Cache invalidé pour {len(post_ids)} posts")
    
    @classmethod
    async def calculate_posts_scores_batch(cls, posts: List[Post], now: datetime = None) -> Dict[str, Dict[str, Any]]:
        """Calcule les scores de plusieurs posts en batch - OPTIMISÉ CONCURRENCE"""
        if not posts:
            return {}
        
        if now is None:
            now = datetime.now()
        
        # Identifier les posts qui ont besoin d'un calcul
        posts_to_calculate = []
        results = {}
        
        with cls._cache_lock:
            for post in posts:
                cache_key = f"score_{post.id}"
                if cache_key in cls._score_cache:
                    cached_data = cls._score_cache[cache_key]
                    if (now - cached_data['calculated_at']).total_seconds() < cls._cache_ttl:
                        results[str(post.id)] = cached_data
                        cls._stats['cache_hits'] += 1
                        continue
                
                posts_to_calculate.append(post)
                cls._stats['cache_misses'] += 1
        
        # Calculer les posts manquants en parallèle
        if posts_to_calculate:
            # BATCH QUERIES : Récupérer toutes les stats d'un coup
            post_ids = [post.id for post in posts_to_calculate]
            
            reactions_task = PostReaction.filter(post_id__in=post_ids).group_by('post_id').count()
            comments_task = Comment.filter(post_id__in=post_ids).group_by('post_id').count()
            
            # Exécuter en parallèle
            tasks = [cls._calculate_single_score_with_stats(post, now, None, None) for post in posts_to_calculate]
            calculated_scores = await asyncio.gather(*tasks)
            
            # Mettre en cache les résultats
            with cls._cache_lock:
                for post, score_data in zip(posts_to_calculate, calculated_scores):
                    cache_key = f"score_{post.id}"
                    cls._score_cache[cache_key] = score_data
                    results[str(post.id)] = score_data
                    cls._stats['total_calculations'] += 1
        
        return results
    
    @classmethod
    async def _calculate_single_score_with_stats(cls, post: Post, now: datetime, reactions_count: Optional[int], comments_count: Optional[int]) -> Dict[str, Any]:
        """Calcule le score d'un post avec des stats pré-calculées"""
        # S'assurer que les datetime sont compatibles (naive)
        post_created_at = post.created_at
        if hasattr(post_created_at, 'tzinfo') and post_created_at.tzinfo is not None:
            post_created_at = post_created_at.replace(tzinfo=None)
        
        if hasattr(now, 'tzinfo') and now.tzinfo is not None:
            now = now.replace(tzinfo=None)
        
        # Si les stats ne sont pas fournies, les calculer
        if reactions_count is None or comments_count is None:
            reactions_count = await PostReaction.filter(post=post).count()
            comments_count = await Comment.filter(post=post).count()
        
        # Âge du post en heures
        age_hours = (now - post_created_at).total_seconds() / 3600
        
        # 1. Score d'engagement (interactions)
        engagement_score = reactions_count * 2 + comments_count * 3
        
        # 2. Score de fraîcheur (décroît avec le temps)
        if age_hours <= 1:
            freshness_score = 100  # Posts très récents
        elif age_hours <= 6:
            freshness_score = 80 - (age_hours - 1) * 10  # Décroissance lente
        elif age_hours <= 24:
            freshness_score = 30 - (age_hours - 6) * 1.5  # Décroissance moyenne
        else:
            freshness_score = max(0, 10 - (age_hours - 24) * 0.5)  # Décroissance lente
        
        # 3. Score de type de contenu
        if post.type == 'video':
            content_score = 30  # Vidéos prioritaires
        elif post.media_url:
            content_score = 20  # Images
        else:
            content_score = 10  # Texte seul
        
        # 4. Score de longueur de contenu (contenu plus long = plus engageant)
        content_length = len(post.content) if post.content else 0
        if content_length > 200:
            length_score = 15
        elif content_length > 100:
            length_score = 10
        elif content_length > 50:
            length_score = 5
        else:
            length_score = 0
        
        # 5. Score de diversité (aléatoire pour éviter la monotonie)
        diversity_score = random.randint(0, 15)
        
        # 6. Score de momentum (posts qui gagnent en engagement)
        # Simulé pour l'instant (en production, comparer avec les stats précédentes)
        momentum_score = min(engagement_score * 0.1, 10)
        
        # Score final pondéré (algorithme Facebook-like)
        final_score = (
            engagement_score * 0.40 +      # 40% engagement (priorité absolue)
            freshness_score * 0.20 +       # 20% fraîcheur
            content_score * 0.15 +         # 15% type de contenu
            momentum_score * 0.15 +        # 15% momentum (trending)
            length_score * 0.05 +          # 5% longueur
            diversity_score * 0.05         # 5% diversité
        )
        
        # Bonus pour les posts avec beaucoup d'engagement récent
        if age_hours <= 2 and engagement_score > 5:
            final_score *= 1.2  # Boost de 20%
        
        return {
            'post_id': str(post.id),
            'final_score': final_score,
            'engagement_score': engagement_score,
            'freshness_score': freshness_score,
            'content_score': content_score,
            'length_score': length_score,
            'momentum_score': momentum_score,
            'diversity_score': diversity_score,
            'reactions_count': reactions_count,
            'comments_count': comments_count,
            'age_hours': age_hours,
            'calculated_at': now
        }
    
    @classmethod
    def get_cache_stats(cls) -> Dict[str, Any]:
        """Retourne les statistiques du cache et de performance"""
        with cls._cache_lock:
            cache_hit_rate = (cls._stats['cache_hits'] / max(1, cls._stats['cache_hits'] + cls._stats['cache_misses'])) * 100
            
            return {
                'cache_size': len(cls._score_cache),
                'cache_hit_rate': f"{cache_hit_rate:.1f}%",
                'total_calculations': cls._stats['total_calculations'],
                'concurrent_calculations': cls._stats['concurrent_calculations'],
                'active_locks': len(cls._calculation_locks),
                'performance': {
                    'cache_hits': cls._stats['cache_hits'],
                    'cache_misses': cls._stats['cache_misses']
                }
            }
    
    @classmethod
    def reset_stats(cls):
        """Remet à zéro les statistiques"""
        with cls._cache_lock:
            cls._stats = {
                'cache_hits': 0,
                'cache_misses': 0,
                'concurrent_calculations': 0,
                'total_calculations': 0
            }