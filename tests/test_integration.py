"""
Tests d'intégration pour vérifier le fonctionnement global
"""
import pytest
from httpx import AsyncClient
from app.models import User, Post, PostType
from app.utils.auth import hash_key


class TestIntegration:
    """Tests d'intégration complets"""
    
    async def test_complete_user_journey(self, client: AsyncClient):
        """Test du parcours complet d'un utilisateur"""
        
        # 1. Inscription
        user_data = {
            "alias": "IntegrationUser",
            "region": "Integration Region",
            "key_hash": hash_key("integration_key_123"),
            "avatar": {"color": "#FF5733", "emoji": "🧪"}
        }
        
        register_response = await client.post("/api/auth/register", json=user_data)
        assert register_response.status_code == 201
        
        auth_data = register_response.json()
        assert "access_token" in auth_data
        
        auth_headers = {"Authorization": f"Bearer {auth_data['access_token']}"}
        user_id = auth_data["user"]["id"]
        
        # 2. Vérifier le profil
        profile_response = await client.get("/api/auth/me", headers=auth_headers)
        assert profile_response.status_code == 200
        assert profile_response.json()["alias"] == "IntegrationUser"
        
        # 3. Créer un post
        post_data = {
            "type": "text",
            "content": "Mon premier post d'intégration!",
            "region": "Integration Region"
        }
        
        post_response = await client.post("/api/posts", json=post_data, headers=auth_headers)
        assert post_response.status_code == 201
        
        post_id = post_response.json()["id"]
        
        # 4. Récupérer le feed
        feed_response = await client.get("/api/posts/feed", headers=auth_headers)
        assert feed_response.status_code == 200
        
        feed_data = feed_response.json()
        assert len(feed_data["posts"]) >= 1
        assert any(post["id"] == post_id for post in feed_data["posts"])
        
        # 5. Réagir au post
        reaction_data = {"type": "like"}
        reaction_response = await client.post(
            f"/api/posts/{post_id}/reactions", 
            json=reaction_data, 
            headers=auth_headers
        )
        assert reaction_response.status_code == 201
        
        # 6. Commenter le post
        comment_data = {"text": "Super post!"}
        comment_response = await client.post(
            f"/api/posts/{post_id}/comments", 
            json=comment_data, 
            headers=auth_headers
        )
        assert comment_response.status_code == 201
        
        # 7. Vérifier les statistiques
        stats_response = await client.get(f"/api/users/{user_id}/stats", headers=auth_headers)
        assert stats_response.status_code == 200
        
        stats = stats_response.json()
        assert stats["posts_count"] >= 1
    
    async def test_multi_user_interaction(self, client: AsyncClient):
        """Test d'interaction entre plusieurs utilisateurs"""
        
        # Créer deux utilisateurs
        users_data = [
            {
                "alias": "User1",
                "region": "Test Region",
                "key_hash": hash_key("user1_key"),
                "avatar": {"color": "#FF0000", "emoji": "👤"}
            },
            {
                "alias": "User2", 
                "region": "Test Region",
                "key_hash": hash_key("user2_key"),
                "avatar": {"color": "#00FF00", "emoji": "👥"}
            }
        ]
        
        auth_headers = []
        user_ids = []
        
        # Inscrire les utilisateurs
        for user_data in users_data:
            response = await client.post("/api/auth/register", json=user_data)
            assert response.status_code == 201
            
            auth_data = response.json()
            auth_headers.append({"Authorization": f"Bearer {auth_data['access_token']}"})
            user_ids.append(auth_data["user"]["id"])
        
        # User1 crée un post
        post_data = {
            "type": "text",
            "content": "Post de User1",
            "region": "Test Region"
        }
        
        post_response = await client.post("/api/posts", json=post_data, headers=auth_headers[0])
        assert post_response.status_code == 201
        post_id = post_response.json()["id"]
        
        # User2 réagit au post de User1
        reaction_data = {"type": "love"}
        reaction_response = await client.post(
            f"/api/posts/{post_id}/reactions", 
            json=reaction_data, 
            headers=auth_headers[1]
        )
        assert reaction_response.status_code == 201
        
        # User2 commente le post de User1
        comment_data = {"text": "Excellent post!"}
        comment_response = await client.post(
            f"/api/posts/{post_id}/comments", 
            json=comment_data, 
            headers=auth_headers[1]
        )
        assert comment_response.status_code == 201
        
        # Vérifier que User1 a reçu des interactions
        stats_response = await client.get(f"/api/users/{user_ids[0]}/stats", headers=auth_headers[0])
        assert stats_response.status_code == 200
        
        stats = stats_response.json()
        assert stats["reactions_received"] >= 1
        assert stats["comments_received"] >= 1
    
    async def test_security_features(self, client: AsyncClient):
        """Test des fonctionnalités de sécurité"""
        
        # Test d'accès non autorisé
        response = await client.get("/api/auth/me")
        assert response.status_code == 401
        
        # Test avec token invalide
        invalid_headers = {"Authorization": "Bearer invalid_token"}
        response = await client.get("/api/auth/me", headers=invalid_headers)
        assert response.status_code == 401
        
        # Test de création de post sans authentification
        post_data = {
            "type": "text",
            "content": "Post non autorisé",
            "region": "Test Region"
        }
        
        response = await client.post("/api/posts", json=post_data)
        assert response.status_code == 401
    
    async def test_data_validation(self, client: AsyncClient):
        """Test de validation des données"""
        
        # Test d'inscription avec données invalides
        invalid_user_data = {
            "alias": "",  # Alias vide
            "region": "Test Region",
            "key_hash": "invalid_hash"  # Hash trop court
        }
        
        response = await client.post("/api/auth/register", json=invalid_user_data)
        assert response.status_code == 422
        
        # Créer un utilisateur valide pour les tests suivants
        valid_user_data = {
            "alias": "ValidUser",
            "region": "Test Region", 
            "key_hash": hash_key("valid_key"),
            "avatar": {"color": "#0000FF", "emoji": "✅"}
        }
        
        register_response = await client.post("/api/auth/register", json=valid_user_data)
        assert register_response.status_code == 201
        
        auth_headers = {"Authorization": f"Bearer {register_response.json()['access_token']}"}
        
        # Test de création de post avec contenu trop long
        invalid_post_data = {
            "type": "text",
            "content": "x" * 3000,  # Contenu trop long
            "region": "Test Region"
        }
        
        response = await client.post("/api/posts", json=invalid_post_data, headers=auth_headers)
        assert response.status_code == 422
    
    async def test_error_handling(self, client: AsyncClient):
        """Test de gestion d'erreurs"""
        
        # Créer un utilisateur
        user_data = {
            "alias": "ErrorTestUser",
            "region": "Test Region",
            "key_hash": hash_key("error_test_key"),
            "avatar": {"color": "#FFFF00", "emoji": "⚠️"}
        }
        
        register_response = await client.post("/api/auth/register", json=user_data)
        auth_headers = {"Authorization": f"Bearer {register_response.json()['access_token']}"}
        
        # Test d'accès à un post inexistant
        fake_post_id = "123e4567-e89b-12d3-a456-426614174000"
        response = await client.get(f"/api/posts/{fake_post_id}", headers=auth_headers)
        assert response.status_code == 404
        
        # Test d'accès à un utilisateur inexistant
        fake_user_id = "123e4567-e89b-12d3-a456-426614174001"
        response = await client.get(f"/api/users/{fake_user_id}", headers=auth_headers)
        assert response.status_code == 404