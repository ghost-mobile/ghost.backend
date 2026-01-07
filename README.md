# 👻 GHOST Backend

**Version:** 1.0.0  
**Réseau social anonyme local avec FastAPI**

## 🚀 Démarrage Rapide

### Prérequis
- Python 3.9+
- PostgreSQL 13+
- Git

### Installation Automatique

```bash
# Cloner le repository
git clone <repository-url>
cd GHOST-backend

# Configuration automatique de l'environnement
python scripts/setup_venv.py

# Activer l'environnement virtuel
# Windows:
activate.bat
# Unix/Mac:
source activate.sh

# Vérifier l'installation
make check-setup

# Initialiser la base de données
make db-init
make db-upgrade

# Démarrer le serveur de développement
make dev
```

### Installation Manuelle

```bash
# Créer l'environnement virtuel
python -m venv venv

# Activer l'environnement virtuel
# Windows:
venv\Scripts\activate
# Unix/Mac:
source venv/bin/activate

# Installer toutes les dépendances
pip install -r requirements.txt

# Configurer l'environnement
cp .env.example .env
# Éditer .env avec vos paramètres

# Initialiser la base de données
aerich init -t app.core.database.TORTOISE_ORM
aerich init-db

# Démarrer le serveur
uvicorn main:app --reload
```

## 📁 Structure du Projet

```
GHOST-backend/
├── app/                    # Code de l'application
│   ├── core/              # Configuration et utilitaires centraux
│   │   ├── config.py      # Configuration de l'application
│   │   ├── database.py    # Configuration de la base de données
│   │   ├── dependencies.py # Dépendances FastAPI
│   │   ├── exceptions.py  # Exceptions personnalisées
│   │   └── middleware.py  # Middlewares personnalisés
│   ├── crud/              # Opérations CRUD
│   ├── routers/           # Routes API
│   ├── services/          # Logique métier
│   ├── utils/             # Utilitaires
│   ├── models.py          # Modèles de données
│   └── schemas.py         # Schémas Pydantic
├── tests/                 # Tests
├── scripts/               # Scripts utilitaires
├── migrations/            # Migrations de base de données
├── uploads/               # Fichiers uploadés
├── logs/                  # Logs de l'application
├── requirements.txt       # Toutes les dépendances (prod + dev)
├── pyproject.toml         # Configuration du projet
├── Dockerfile             # Image Docker
├── docker-compose.yml     # Services Docker
├── Makefile              # Commandes d'automatisation
└── main.py               # Point d'entrée de l'application
```

## 🛠️ Commandes Disponibles

### Développement
```bash
make dev                   # Démarrer le serveur de développement
make dev-debug            # Démarrer avec logs de debug
make check-setup          # Vérifier la configuration
make clean                # Nettoyer les fichiers temporaires
```

### Tests
```bash
make test                 # Exécuter tous les tests
make test-unit           # Tests unitaires seulement
make test-integration    # Tests d'intégration seulement
make test-coverage       # Tests avec rapport de couverture
make test-fast           # Tests rapides (sans les lents)
```

### Qualité du Code
```bash
make format              # Formater le code (black + isort)
make lint                # Vérifications de style (flake8 + mypy)
make security            # Vérifications de sécurité (bandit + safety)
make qa                  # Toutes les vérifications qualité
```

### Base de Données
```bash
make db-init             # Initialiser Aerich
make db-migrate          # Créer une nouvelle migration
make db-upgrade          # Appliquer les migrations
make db-downgrade        # Annuler la dernière migration
make db-reset            # Réinitialiser la base (⚠️ destructif)
```

### Docker
```bash
make docker-build        # Construire l'image Docker
make docker-run          # Exécuter le conteneur
make docker-compose-up   # Démarrer tous les services
make docker-compose-down # Arrêter tous les services
```

### Documentation
```bash
make docs                # Générer la documentation
make docs-serve          # Servir la documentation localement
```

## 🔧 Configuration

### Variables d'Environnement

Copiez `.env.example` vers `.env` et configurez :

```bash
# Configuration de base
DEBUG=true
HOST=0.0.0.0
PORT=8000

# Base de données
DATABASE_URL=postgresql://user:password@localhost:5432/ghost_db

# Sécurité
SECRET_KEY=your-secret-key
JWT_SECRET_KEY=your-jwt-secret
```

### Configuration de la Base de Données

1. **PostgreSQL (Recommandé pour la production)**
```bash
# Installer PostgreSQL
# Créer la base de données
createdb ghost_db

# Configurer dans .env
DATABASE_URL=postgresql://user:password@localhost:5432/ghost_db
```

2. **SQLite (Développement)**
```bash
# Configurer dans .env
DATABASE_URL=sqlite://./ghost.db
```

## 🐳 Docker

### Développement avec Docker Compose

```bash
# Démarrer tous les services
docker-compose up -d

# Voir les logs
docker-compose logs -f api

# Arrêter les services
docker-compose down
```

### Production avec Docker

```bash
# Construire l'image de production
docker build -t ghost-backend:latest .

# Exécuter en production
docker run -p 8000:8000 \
  -e DATABASE_URL=postgresql://... \
  -e SECRET_KEY=... \
  ghost-backend:latest
```

## 🧪 Tests

### Structure des Tests
```
tests/
├── __init__.py
├── conftest.py           # Configuration pytest
├── test_auth.py          # Tests d'authentification
├── test_users.py         # Tests utilisateurs
├── test_posts.py         # Tests posts
└── integration/          # Tests d'intégration
```

### Exécution des Tests
```bash
# Tous les tests
pytest

# Tests avec couverture
pytest --cov=app --cov-report=html

# Tests spécifiques
pytest tests/test_auth.py -v

# Tests par marqueur
pytest -m "unit" -v
pytest -m "integration" -v
```

## 📊 Monitoring et Logs

### Logs
```bash
# Voir les logs en temps réel
tail -f logs/app.log

# Logs avec Docker
docker-compose logs -f api
```

### Health Check
```bash
# Vérifier l'état de l'API
curl http://localhost:8000/health

# Avec make
make health-check
```

## 🔒 Sécurité

### Bonnes Pratiques Implémentées
- ✅ Hachage des mots de passe avec Argon2
- ✅ JWT avec expiration
- ✅ Validation des entrées avec Pydantic
- ✅ Protection CORS configurée
- ✅ Rate limiting
- ✅ Headers de sécurité
- ✅ Validation des fichiers uploadés
- ✅ Scan de sécurité avec Bandit

### Vérifications de Sécurité
```bash
# Scanner les vulnérabilités
make security

# Vérifier les dépendances
safety check -r requirements.txt

# Analyse statique
bandit -r app/
```

## 🚀 Déploiement

### Déploiement Local
```bash
# Mode production
GHOST_ENV=production uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4

# Avec Gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Déploiement Docker
```bash
# Production avec Docker Compose
docker-compose --profile production up -d
```

## 🤝 Contribution

### Workflow de Développement
1. Fork le projet
2. Créer une branche feature (`git checkout -b feature/amazing-feature`)
3. Installer les hooks pre-commit (`make pre-commit-install`)
4. Faire les modifications
5. Exécuter les tests (`make test`)
6. Vérifier la qualité (`make qa`)
7. Commit (`git commit -m 'Add amazing feature'`)
8. Push (`git push origin feature/amazing-feature`)
9. Créer une Pull Request

### Standards de Code
- **Formatage:** Black (88 caractères)
- **Import:** isort avec profil Black
- **Linting:** Flake8 + MyPy
- **Tests:** pytest avec couverture > 80%
- **Documentation:** Docstrings Google style

## 📚 Documentation API

Une fois le serveur démarré, accédez à :
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

## 🐛 Dépannage

### Problèmes Courants

**Erreur de base de données**
```bash
# Vérifier la connexion
make db-health

# Réinitialiser les migrations
make db-reset
```

**Erreur de dépendances**
```bash
# Réinstaller les dépendances
pip install -r requirements-dev.txt --force-reinstall

# Vérifier l'environnement
make check-setup
```

**Erreur de permissions**
```bash
# Créer les dossiers nécessaires
mkdir -p uploads logs
chmod 755 uploads logs
```

## 📄 Licence

Ce projet est sous licence MIT. Voir le fichier [LICENSE](LICENSE) pour plus de détails.

## 👥 Équipe

- **GHOST Team** - Développement initial

## 🔗 Liens Utiles

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Tortoise ORM Documentation](https://tortoise-orm.readthedocs.io/)
- [Pydantic Documentation](https://pydantic-docs.helpmanual.io/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)

---

**Version:** 1.0.0 | **Dernière mise à jour:** $(date +%Y-%m-%d)