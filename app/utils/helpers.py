"""
Fonctions utilitaires générales
"""
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from uuid import UUID


def format_time_ago(created_at: datetime) -> str:
    """Formate une date en temps relatif (ex: 'Il y a 2 min')"""
    now = datetime.now()
    diff = now - created_at
    
    if diff.total_seconds() < 60:
        return "À l'instant"
    elif diff.total_seconds() < 3600:
        minutes = int(diff.total_seconds() / 60)
        return f"Il y a {minutes} min"
    elif diff.total_seconds() < 86400:
        hours = int(diff.total_seconds() / 3600)
        return f"Il y a {hours}h"
    else:
        days = int(diff.total_seconds() / 86400)
        if days == 1:
            return "Hier"
        elif days < 7:
            return f"Il y a {days}j"
        else:
            return created_at.strftime("%d/%m/%Y")


def sanitize_content(content: str) -> str:
    """Nettoie et sanitise le contenu utilisateur"""
    if not content:
        return ""
    
    # Supprimer les espaces en début/fin
    content = content.strip()
    
    # Remplacer les retours à la ligne multiples
    content = '\n'.join(line.strip() for line in content.split('\n'))
    
    # Limiter les retours à la ligne consécutifs
    while '\n\n\n' in content:
        content = content.replace('\n\n\n', '\n\n')
    
    return content


def generate_pagination_info(
    total_items: int,
    current_page: int,
    page_size: int
) -> Dict[str, Any]:
    """Génère les informations de pagination"""
    total_pages = (total_items + page_size - 1) // page_size
    
    return {
        "total_items": total_items,
        "total_pages": total_pages,
        "current_page": current_page,
        "page_size": page_size,
        "has_next": current_page < total_pages,
        "has_previous": current_page > 1,
        "next_page": current_page + 1 if current_page < total_pages else None,
        "previous_page": current_page - 1 if current_page > 1 else None
    }


def is_valid_uuid(uuid_string: str) -> bool:
    """Vérifie si une chaîne est un UUID valide"""
    try:
        UUID(uuid_string)
        return True
    except ValueError:
        return False


def calculate_trending_score(
    reactions_count: int,
    comments_count: int,
    created_at: datetime,
    decay_hours: int = 24
) -> float:
    """Calcule un score de tendance pour un post"""
    # Score de base basé sur l'engagement
    base_score = reactions_count * 1.0 + comments_count * 2.0
    
    # Facteur de décroissance temporelle
    hours_old = (datetime.now() - created_at).total_seconds() / 3600
    decay_factor = max(0.1, 1.0 - (hours_old / decay_hours))
    
    return base_score * decay_factor


def extract_hashtags(content: str) -> list[str]:
    """Extrait les hashtags d'un contenu"""
    import re
    hashtag_pattern = r'#\w+'
    hashtags = re.findall(hashtag_pattern, content.lower())
    return list(set(hashtags))  # Supprimer les doublons


def mask_sensitive_data(data: Dict[str, Any], fields: list[str]) -> Dict[str, Any]:
    """Masque les données sensibles dans un dictionnaire"""
    masked_data = data.copy()
    for field in fields:
        if field in masked_data:
            masked_data[field] = "***"
    return masked_data