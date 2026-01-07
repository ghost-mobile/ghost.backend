"""
Tests pour la nouvelle logique d'authentification séparée
"""
import pytest
from unittest.mock import AsyncMock, patch
from app.services.auth_service import AuthService
from app.core.exceptions import DeviceAlreadyRegisteredException, DeviceNotRegisteredException, InvalidCredentialsException
from app.models import User


class TestAuthSeparation:
    """Tests pour la séparation inscription/connexion"""

    @pytest.fixture
    def mock_user_data(self):
        """Données de test pour un utilisateur"""
        return {
            "id": "test-user-id",
            "alias": "TestUser",
            "avatar": {"color": "blue"},
            "region": "Anonyme",
            "key_hash": "a" * 64,  # Hash SHA256 simulé
            "device_id": "test-device-123",
            "device_fingerprint": "fp_test123",
            "created_at": "2024-01-01T00:00:00Z"
        }

    @pytest.mark.asyncio
    async def test_register_new_device_success(self, mock_user_data):
        """Test d'inscription réussie pour un nouvel appareil"""
        
        # Mock: Aucun utilisateur existant avec ce device_id
        with patch.object(User, 'get_or_none', return_value=None):
            # Mock: Création d'utilisateur réussie
            with patch.object(AuthService, '_create_new_user') as mock_create:
                mock_create.return_value = AsyncMock()
                
                # Test
                result = await AuthService.register(
                    key_hash=mock_user_data["key_hash"],
                    device_id=mock_user_data["device_id"],
                    device_fingerprint=mock_user_data["device_fingerprint"]
                )
                
                # Vérifications
                mock_create.assert_called_once_with(
                    mock_user_data["key_hash"],
                    mock_user_data["device_id"],
                    mock_user_data["device_fingerprint"]
                )

    @pytest.mark.asyncio
    async def test_register_existing_device_fails(self, mock_user_data):
        """Test d'inscription échouée pour un appareil déjà enregistré"""
        
        # Mock: Utilisateur existant avec ce device_id
        mock_existing_user = AsyncMock()
        mock_existing_user.device_id = mock_user_data["device_id"]
        
        with patch.object(User, 'get_or_none', return_value=mock_existing_user):
            # Test
            with pytest.raises(DeviceAlreadyRegisteredException) as exc_info:
                await AuthService.register(
                    key_hash=mock_user_data["key_hash"],
                    device_id=mock_user_data["device_id"]
                )
            
            # Vérifications
            assert "déjà enregistré" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_register_existing_key_fails(self, mock_user_data):
        """Test d'inscription échouée pour une clé déjà utilisée"""
        
        # Mock: Aucun device_id existant, mais clé déjà utilisée
        mock_existing_user = AsyncMock()
        mock_existing_user.key_hash = mock_user_data["key_hash"]
        
        with patch.object(User, 'get_or_none') as mock_get:
            # Premier appel (device_id) : None
            # Deuxième appel (key_hash) : utilisateur existant
            mock_get.side_effect = [None, mock_existing_user]
            
            # Test
            with pytest.raises(InvalidCredentialsException) as exc_info:
                await AuthService.register(
                    key_hash=mock_user_data["key_hash"],
                    device_id=mock_user_data["device_id"]
                )
            
            # Vérifications
            assert "déjà utilisée" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_login_existing_device_success(self, mock_user_data):
        """Test de connexion réussie pour un appareil enregistré"""
        
        # Mock: Utilisateur existant avec device_id et key_hash correspondants
        mock_user = AsyncMock()
        mock_user.device_id = mock_user_data["device_id"]
        mock_user.key_hash = mock_user_data["key_hash"]
        mock_user.password_hash = None  # Pas de mot de passe
        mock_user.save = AsyncMock()
        
        with patch.object(User, 'get_or_none', return_value=mock_user):
            with patch('app.utils.auth.create_access_token', return_value="test-token"):
                with patch('app.schemas.UserResponse.from_orm', return_value=mock_user_data):
                    # Test
                    result = await AuthService.login(
                        key_hash=mock_user_data["key_hash"],
                        device_id=mock_user_data["device_id"]
                    )
                    
                    # Vérifications
                    assert result.access_token == "test-token"
                    assert result.token_type == "bearer"
                    mock_user.save.assert_called_once()

    @pytest.mark.asyncio
    async def test_login_unregistered_device_fails(self, mock_user_data):
        """Test de connexion échouée pour un appareil non enregistré"""
        
        # Mock: Aucun utilisateur avec ce device_id
        with patch.object(User, 'get_or_none', return_value=None):
            # Test
            with pytest.raises(DeviceNotRegisteredException) as exc_info:
                await AuthService.login(
                    key_hash=mock_user_data["key_hash"],
                    device_id=mock_user_data["device_id"]
                )
            
            # Vérifications
            assert "pas enregistré" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_login_wrong_key_fails(self, mock_user_data):
        """Test de connexion échouée avec une mauvaise clé"""
        
        # Mock: Utilisateur existant mais avec une clé différente
        mock_user = AsyncMock()
        mock_user.device_id = mock_user_data["device_id"]
        mock_user.key_hash = "b" * 64  # Clé différente
        
        with patch.object(User, 'get_or_none', return_value=mock_user):
            # Test
            with pytest.raises(InvalidCredentialsException) as exc_info:
                await AuthService.login(
                    key_hash=mock_user_data["key_hash"],
                    device_id=mock_user_data["device_id"]
                )
            
            # Vérifications
            assert "invalide" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_login_with_password_success(self, mock_user_data):
        """Test de connexion réussie avec mot de passe"""
        
        # Mock: Utilisateur avec mot de passe
        mock_user = AsyncMock()
        mock_user.device_id = mock_user_data["device_id"]
        mock_user.key_hash = mock_user_data["key_hash"]
        mock_user.password_hash = "hashed_password"
        mock_user.save = AsyncMock()
        
        with patch.object(User, 'get_or_none', return_value=mock_user):
            with patch('app.utils.auth.verify_password', return_value=True):
                with patch('app.utils.auth.create_access_token', return_value="test-token"):
                    with patch('app.schemas.UserResponse.from_orm', return_value=mock_user_data):
                        # Test
                        result = await AuthService.login(
                            key_hash=mock_user_data["key_hash"],
                            device_id=mock_user_data["device_id"],
                            password="correct_password"
                        )
                        
                        # Vérifications
                        assert result.access_token == "test-token"

    @pytest.mark.asyncio
    async def test_login_with_wrong_password_fails(self, mock_user_data):
        """Test de connexion échouée avec mauvais mot de passe"""
        
        # Mock: Utilisateur avec mot de passe
        mock_user = AsyncMock()
        mock_user.device_id = mock_user_data["device_id"]
        mock_user.key_hash = mock_user_data["key_hash"]
        mock_user.password_hash = "hashed_password"
        
        with patch.object(User, 'get_or_none', return_value=mock_user):
            with patch('app.utils.auth.verify_password', return_value=False):
                # Test
                with pytest.raises(InvalidCredentialsException) as exc_info:
                    await AuthService.login(
                        key_hash=mock_user_data["key_hash"],
                        device_id=mock_user_data["device_id"],
                        password="wrong_password"
                    )
                
                # Vérifications
                assert "incorrect" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_check_device_status_registered(self, mock_user_data):
        """Test de vérification du statut d'un appareil enregistré"""
        
        # Mock: Utilisateur existant
        mock_user = AsyncMock()
        mock_user.id = mock_user_data["id"]
        mock_user.device_id = mock_user_data["device_id"]
        
        with patch.object(User, 'get_or_none', return_value=mock_user):
            # Test
            result = await AuthService.check_device_status(mock_user_data["device_id"])
            
            # Vérifications
            assert result["registered"] is True
            assert result["user_id"] == mock_user_data["id"]

    @pytest.mark.asyncio
    async def test_check_device_status_unregistered(self, mock_user_data):
        """Test de vérification du statut d'un appareil non enregistré"""
        
        # Mock: Aucun utilisateur
        with patch.object(User, 'get_or_none', return_value=None):
            # Test
            result = await AuthService.check_device_status(mock_user_data["device_id"])
            
            # Vérifications
            assert result["registered"] is False
            assert result["user_id"] is None


class TestAuthServiceDeprecated:
    """Tests pour la méthode dépréciée register_or_login"""

    @pytest.mark.asyncio
    async def test_register_or_login_shows_deprecation_warning(self, mock_user_data):
        """Test que la méthode dépréciée affiche un avertissement"""
        
        with patch.object(User, 'get_or_none', return_value=None):
            with patch.object(AuthService, 'register') as mock_register:
                mock_register.return_value = AsyncMock()
                
                # Test avec capture des warnings
                with pytest.warns(DeprecationWarning, match="déprécié"):
                    await AuthService.register_or_login(
                        key_hash=mock_user_data["key_hash"],
                        device_hash=mock_user_data["device_id"]
                    )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])