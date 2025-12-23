"""
Générateurs d'alias et d'avatars pour les utilisateurs anonymes
"""
import random
from typing import Dict, Any


class AliasGenerator:
    """Générateur d'alias anonymes"""
    
    ADJECTIVES = [
        "Mystérieux", "Sombre", "Lumineux", "Rapide", "Silencieux",
        "Éthéré", "Nocturne", "Spectral", "Invisible", "Fantomatique",
        "Neon", "Cyber", "Digital", "Quantum", "Plasma", "Cosmic",
        "Électrique", "Magnétique", "Atomique", "Virtuel"
    ]
    
    NOUNS = [
        "Spectre", "Fantôme", "Ombre", "Esprit", "Âme",
        "Phantom", "Ghost", "Wraith", "Shade", "Spirit",
        "Entity", "Being", "Presence", "Force", "Energy",
        "Walker", "Rider", "Hunter", "Seeker", "Wanderer"
    ]
    
    @classmethod
    def generate(cls) -> str:
        """Génère un alias anonyme unique"""
        adjective = random.choice(cls.ADJECTIVES)
        noun = random.choice(cls.NOUNS)
        number = random.randint(100, 9999)
        return f"{adjective}{noun}#{number}"


class AvatarGenerator:
    """Générateur d'avatars abstraits"""
    
    COLORS = [
        "#f9f506", "#ff6b6b", "#4ecdc4", "#45b7d1", 
        "#96ceb4", "#feca57", "#ff9ff3", "#54a0ff",
        "#5f27cd", "#00d2d3", "#ff9ff3", "#54a0ff",
        "#10ac84", "#ee5a24", "#0abde3", "#c44569"
    ]
    
    SHAPES = ["circle", "square", "triangle", "hexagon", "diamond", "star"]
    PATTERNS = ["solid", "gradient", "dots", "lines", "waves", "geometric"]
    
    @classmethod
    def generate(cls) -> Dict[str, Any]:
        """Génère un avatar abstrait"""
        return {
            "primary_color": random.choice(cls.COLORS),
            "secondary_color": random.choice(cls.COLORS),
            "shape": random.choice(cls.SHAPES),
            "pattern": random.choice(cls.PATTERNS),
            "seed": random.randint(1000, 9999),
            "style": random.choice(["minimal", "detailed", "abstract"])
        }