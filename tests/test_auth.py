"""
Tests pour l'authentification
"""
import pytest
from httpx import AsyncClient
from app.utils.auth import hash_key, create_access_token, verify_token, get_password_hash, verify_password
from app.models import User


class TestAuthUtils:
    """Tests des utilitaires d'authentification"""
    
    def test_hash_key(self):
        """Test du hachage de clé"""
        key = "test_key_123"
        hashed = hash_key(key)
        
        assert len(hashed) == 64  # SHA256 produces 64 character hex string
        assert hashed != key
        assert hash_key(key) == hashed  # Consistent hashing
    
    def test_password_hashing(self):
        """Test du hachage de mot de passe avec Argon2"""
        password = "test_password_123"
        hashed = get_password_hash(password)
        
        assert hashed != password
        assert verify_password(password, hashed)
        assert not verify_password("wrong_password", hashed)
    
    def test_jwt_token_creation_and_verification(self):
        """Test de création et vérification des tokens JWT"""
        user_id = "123e4567-e89b-12d3-a456-426614174000"
        
        # Create access token
        access_token = create_access_token(subject=user_id)
        assert access_token is not None
        
        # Verify token
        verified_subject = verify_token(access_token, token_type="access")
        assert verified_subject == user_id
        
        # Test invalid token
        invalid_subject = verify_token("invalid_token")
        assert invalid_subject is None


class TestAuthEndpoints:
    """Tests des endpoints d'authentification"""
    
    async def test_register_user(self, client: AsyncClient):
        """Test d'inscription d'un utilisateur"""
        user_data = {
            "alias": "NewUser",
            "region": "Test Region",
            "key_hash": hash_key("new_user_key_789"),
            "avatar": {"color": "#0000FF", "emoji": "🚀"}
        }
        
        response = await client.post("/api/auth/register", json=user_data)
        assert response.status_code == 201
        
        data = response.json()
        assert "access_token" in data
        assert "user" in data
        assert data["user"]["alias"] == "NewUser"
    
    async def test_register_duplicate_key(self, client: AsyncClient, test_user: User):
        """Test d'inscription avec une clé déjà utilisée"""
        user_data = {
            "alias": "DuplicateUser",
            "region": "Test Region",
            "key_hash": test_user.key_hash,  # Same key as existing user
            "avatar": {"color": "#FF00FF", "emoji": "⚡"}
        }
        
        response = await client.post("/api/auth/register", json=user_data)
        assert response.status_code == 400
        assert "déjà utilisée" in response.json()["detail"]
    
    async def test_login_with_key(self, client: AsyncClient, test_user: User):
        """Test de connexion avec clé"""
        login_data = {
            "key_hash": test_user.key_hash
        }
        
        response = await client.post("/api/auth/login", json=login_data)
        assert response.status_code == 200
        
        data = response.json()
        assert "access_token" in data
        assert data["user"]["id"] == str(test_user.id)
    
    async def test_login_with_invalid_key(self, client: AsyncClient):
        """Test de connexion avec clé invalide"""
        login_data = {
            "key_hash": hash_key("invalid_key")
        }
        
        response = await client.post("/api/auth/login", json=login_data)
        assert response.status_code == 401
        assert "Clé invalide" in response.json()["detail"]
    
    async def test_set_password(self, client: AsyncClient, test_user: User, auth_headers: dict):
        """Test de définition de mot de passe"""
        password_data = {
            "password": "secure_password_123"
        }
        
        response = await client.post(
            "/api/auth/set-password", 
            json=password_data, 
            headers=auth_headers
        )
        assert response.status_code == 200
        
        # Verify password was set
        updated_user = await User.get(id=test_user.id)
        assert updated_user.password_hash is not None
        assert verify_password("secure_password_123", updated_user.password_hash)
    
    async def test_login_with_password(self, client: AsyncClient):
        """Test de connexion avec mot de passe"""
        # First create user with password
        user_data = {
            "alias": "PasswordUser",
            "region": "Test Region",
            "key_hash": hash_key("password_user_key"),
            "avatar": {"color": "#FFFF00", "emoji": "🔐"}
        }
        
        register_response = await client.post("/api/auth/register", json=user_data)
        assert register_response.status_code == 201
        
        # Set password
        auth_token = register_response.json()["access_token"]
        password_data = {"password": "user_password_123"}
        
        await client.post(
            "/api/auth/set-password",
            json=password_data,
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        
        # Login with key and password
        login_data = {
            "key_hash": hash_key("password_user_key"),
            "password": "user_password_123"
        }
        
        response = await client.post("/api/auth/login", json=login_data)
        assert response.status_code == 200
        
        # Try login with wrong password
        login_data["password"] = "wrong_password"
        response = await client.post("/api/auth/login", json=login_data)
        assert response.status_code == 401
    
    async def test_get_current_user(self, client: AsyncClient, test_user: User, auth_headers: dict):
        """Test de récupération de l'utilisateur actuel"""
        response = await client.get("/api/auth/me", headers=auth_headers)
        assert response.status_code == 200
        
        data = response.json()
        assert data["id"] == str(test_user.id)
        assert data["alias"] == test_user.alias
    
    async def test_unauthorized_access(self, client: AsyncClient):
        """Test d'accès non autorisé"""
        response = await client.get("/api/auth/me")
        assert response.status_code == 401
        
        # Test with invalid token
        invalid_headers = {"Authorization": "Bearer invalid_token"}
        response = await client.get("/api/auth/me", headers=invalid_headers)
        assert response.status_code == 401