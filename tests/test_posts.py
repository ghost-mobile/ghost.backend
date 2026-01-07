"""
Tests pour les posts
"""
import pytest
from httpx import AsyncClient
from app.models import User, Post, PostType
from app.utils.auth import hash_key


class TestPostEndpoints:
    """Tests des endpoints posts"""
    
    async def test_create_post(self, client: AsyncClient, test_user: User, auth_headers: dict):
        """Test de création de post"""
        post_data = {
            "type": "text",
            "content": "Ceci est un post de test",
            "region": "Test Region"
        }
        
        response = await client.post("/api/posts", json=post_data, headers=auth_headers)
        assert response.status_code == 201
        
        data = response.json()
        assert data["content"] == "Ceci est un post de test"
        assert data["user"]["id"] == str(test_user.id)
        assert data["type"] == "text"
    
    async def test_get_post(self, client: AsyncClient, test_user: User, auth_headers: dict):
        """Test de récupération d'un post"""
        # Create a post first
        post = await Post.create(
            user=test_user,
            type=PostType.TEXT,
            content="Post pour test de récupération",
            region="Test Region"
        )
        
        response = await client.get(f"/api/posts/{post.id}", headers=auth_headers)
        assert response.status_code == 200
        
        data = response.json()
        assert data["id"] == str(post.id)
        assert data["content"] == "Post pour test de récupération"   
 
    async def test_get_feed(self, client: AsyncClient, test_user: User, auth_headers: dict):
        """Test de récupération du feed"""
        # Create multiple posts
        for i in range(3):
            await Post.create(
                user=test_user,
                type=PostType.TEXT,
                content=f"Post de feed {i}",
                region="Test Region"
            )
        
        response = await client.get("/api/posts/feed", headers=auth_headers)
        assert response.status_code == 200
        
        data = response.json()
        assert "posts" in data
        assert len(data["posts"]) >= 3
    
    async def test_react_to_post(self, client: AsyncClient, test_user: User, auth_headers: dict):
        """Test de réaction à un post"""
        # Create a post
        post = await Post.create(
            user=test_user,
            type=PostType.TEXT,
            content="Post pour test de réaction",
            region="Test Region"
        )
        
        reaction_data = {"type": "like"}
        response = await client.post(
            f"/api/posts/{post.id}/reactions", 
            json=reaction_data, 
            headers=auth_headers
        )
        assert response.status_code == 201
    
    async def test_delete_post(self, client: AsyncClient, test_user: User, auth_headers: dict):
        """Test de suppression de post"""
        # Create a post
        post = await Post.create(
            user=test_user,
            type=PostType.TEXT,
            content="Post à supprimer",
            region="Test Region"
        )
        
        response = await client.delete(f"/api/posts/{post.id}", headers=auth_headers)
        assert response.status_code == 204
        
        # Verify post is deleted
        deleted_post = await Post.get_or_none(id=post.id)
        assert deleted_post is None


class TestPostCRUD:
    """Tests des opérations CRUD posts"""
    
    async def test_create_post_with_crud(self, test_user: User):
        """Test de création de post avec CRUD"""
        from app.crud.post import post as post_crud
        from app.schemas import PostCreate
        
        post_data = PostCreate(
            type=PostType.TEXT,
            content="Post créé avec CRUD",
            region="CRUD Region"
        )
        
        created_post = await post_crud.create_post(obj_in=post_data, user=test_user)
        assert created_post.content == "Post créé avec CRUD"
        assert created_post.user.id == test_user.id
    
    async def test_get_posts_by_user(self, test_user: User):
        """Test de récupération des posts par utilisateur"""
        from app.crud.post import post as post_crud
        
        # Create posts
        for i in range(3):
            await Post.create(
                user=test_user,
                type=PostType.TEXT,
                content=f"Post utilisateur {i}",
                region="Test Region"
            )
        
        posts = await post_crud.get_posts_by_user(user_id=test_user.id, limit=10)
        assert len(posts) >= 3
        assert all(post.user.id == test_user.id for post in posts)