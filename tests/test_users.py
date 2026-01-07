"""
Tests pour les utilisateurs
"""
import pytest
from httpx import AsyncClient
from app.models import User
from app.utils.auth import hash_key


class TestUserEndpoints:
    """Tests des endpoints utilisateurs"""
    
    async def test_get_user_profile(self, client: AsyncClient, test_user: User, auth_headers: dict):
        """Test de récupération du profil utilisateur"""
        response = await client.get(f"/api/users/{test_user.id}", headers=auth_headers)
        assert response.status_code == 200
        
        data = response.json()
        assert data["id"] == str(test_user.id)
        assert data["alias"] == test_user.alias
        assert data["region"] == test_user.region
    
    async def test_get_nonexistent_user(self, client: AsyncClient, auth_headers: dict):
        """Test de récupération d'un utilisateur inexistant"""
        fake_id = "123e4567-e89b-12d3-a456-426614174000"
        response = await client.get(f"/api/users/{fake_id}", headers=auth_headers)
        assert response.status_code == 404
    
    async def test_update_user_profile(self, client: AsyncClient, test_user: User, auth_headers: dict):
        """Test de mise à jour du profil utilisateur"""
        update_data = {
            "alias": "UpdatedAlias",
            "region": "Updated Region"
        }
        
        response = await client.put(
            f"/api/users/{test_user.id}", 
            json=update_data, 
            headers=auth_headers
        )
        assert response.status_code == 200
        
        data = response.json()
        assert data["alias"] == "UpdatedAlias"
        assert data["region"] == "Updated Region"
        
        # Verify in database
        updated_user = await User.get(id=test_user.id)
        assert updated_user.alias == "UpdatedAlias"
        assert updated_user.region == "Updated Region"
    
    async def test_update_other_user_profile(self, client: AsyncClient, another_test_user: User, auth_headers: dict):
        """Test de mise à jour du profil d'un autre utilisateur (doit échouer)"""
        update_data = {
            "alias": "HackedAlias"
        }
        
        response = await client.put(
            f"/api/users/{another_test_user.id}", 
            json=update_data, 
            headers=auth_headers
        )
        assert response.status_code == 403
    
    async def test_get_user_stats(self, client: AsyncClient, test_user: User, auth_headers: dict):
        """Test de récupération des statistiques utilisateur"""
        response = await client.get(f"/api/users/{test_user.id}/stats", headers=auth_headers)
        assert response.status_code == 200
        
        data = response.json()
        assert "posts_count" in data
        assert "reactions_received" in data
        assert "comments_received" in data
        assert isinstance(data["posts_count"], int)
    
    async def test_search_users(self, client: AsyncClient, auth_headers: dict):
        """Test de recherche d'utilisateurs"""
        # Create additional users for search
        await User.create(
            alias="SearchUser1",
            region="Search Region",
            key_hash=hash_key("search_key_1"),
            avatar={"color": "#FF0000", "emoji": "🔍"}
        )
        await User.create(
            alias="SearchUser2",
            region="Search Region",
            key_hash=hash_key("search_key_2"),
            avatar={"color": "#00FF00", "emoji": "🔎"}
        )
        
        # Search by alias
        response = await client.get("/api/users/search?q=SearchUser", headers=auth_headers)
        assert response.status_code == 200
        
        data = response.json()
        assert len(data) >= 2
        assert all("SearchUser" in user["alias"] for user in data)
    
    async def test_get_users_by_region(self, client: AsyncClient, auth_headers: dict):
        """Test de récupération des utilisateurs par région"""
        # Create users in specific region
        region = "TestRegion123"
        await User.create(
            alias="RegionUser1",
            region=region,
            key_hash=hash_key("region_key_1"),
            avatar={"color": "#0000FF", "emoji": "🌍"}
        )
        await User.create(
            alias="RegionUser2",
            region=region,
            key_hash=hash_key("region_key_2"),
            avatar={"color": "#FF00FF", "emoji": "🌎"}
        )
        
        response = await client.get(f"/api/users/region/{region}", headers=auth_headers)
        assert response.status_code == 200
        
        data = response.json()
        assert len(data) >= 2
        assert all(user["region"] == region for user in data)


class TestUserCRUD:
    """Tests des opérations CRUD utilisateurs"""
    
    async def test_create_user_with_crud(self):
        """Test de création d'utilisateur avec CRUD"""
        from app.crud.user import user as user_crud
        from app.schemas import UserCreate
        
        user_data = UserCreate(
            alias="CRUDUser",
            region="CRUD Region",
            key_hash=hash_key("crud_key_123"),
            avatar={"color": "#FFFF00", "emoji": "⚙️"}
        )
        
        created_user = await user_crud.create_user(obj_in=user_data)
        assert created_user.alias == "CRUDUser"
        assert created_user.region == "CRUD Region"
        assert created_user.key_hash == hash_key("crud_key_123")
    
    async def test_get_user_by_key_hash(self, test_user: User):
        """Test de récupération d'utilisateur par hash de clé"""
        from app.crud.user import user as user_crud
        
        found_user = await user_crud.get_by_key_hash(key_hash=test_user.key_hash)
        assert found_user is not None
        assert found_user.id == test_user.id
        
        # Test with non-existent key
        not_found = await user_crud.get_by_key_hash(key_hash="nonexistent_hash")
        assert not_found is None
    
    async def test_authenticate_user(self, test_user: User):
        """Test d'authentification utilisateur"""
        from app.crud.user import user as user_crud
        
        # Test authentication with key only
        authenticated = await user_crud.authenticate(key_hash=test_user.key_hash)
        assert authenticated is not None
        assert authenticated.id == test_user.id
        
        # Test with wrong key
        not_authenticated = await user_crud.authenticate(key_hash="wrong_key")
        assert not_authenticated is None
    
    async def test_user_stats(self, test_user: User):
        """Test des statistiques utilisateur"""
        from app.crud.user import user as user_crud
        
        stats = await user_crud.get_user_stats(user_id=test_user.id)
        assert "posts_count" in stats
        assert "reactions_received" in stats
        assert "comments_received" in stats
        assert stats["posts_count"] == 0  # New user has no posts