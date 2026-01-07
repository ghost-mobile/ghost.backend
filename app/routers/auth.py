from fastapi import APIRouter, HTTPException, Depends
from app.schemas import RegisterRequest, LoginRequest, AuthResponse, PasswordSetRequest, UserResponse, DeviceStatusResponse
from app.services.auth_service import AuthService
from app.core.dependencies import get_current_user
from app.core.exceptions import DeviceAlreadyRegisteredException, DeviceNotRegisteredException, InvalidCredentialsException
from app.models import User

router = APIRouter(prefix="/auth", tags=["auth"])


@router.get("/device-status/{device_id}", response_model=DeviceStatusResponse)
async def check_device_status(device_id: str):
    """Vérifie si un appareil est déjà enregistré"""
    try:
        status = await AuthService.check_device_status(device_id)
        return DeviceStatusResponse(**status)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/register", response_model=AuthResponse)
async def register(register_data: RegisterRequest):
    """
    Inscription d'un nouvel utilisateur
    Règles: Un appareil ne peut s'inscrire qu'une seule fois
    """
    try:
        result = await AuthService.register(
            register_data.key_hash,
            register_data.device_id,
            register_data.device_fingerprint
        )
        return result
    except DeviceAlreadyRegisteredException as e:
        raise HTTPException(status_code=409, detail=str(e))
    except InvalidCredentialsException as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/login", response_model=AuthResponse)
async def login(login_data: LoginRequest):
    """
    Connexion d'un utilisateur existant
    Règles: L'appareil doit être déjà enregistré
    """
    try:
        result = await AuthService.login(
            login_data.key_hash,
            login_data.device_id,
            login_data.password
        )
        return result
    except DeviceNotRegisteredException as e:
        raise HTTPException(status_code=404, detail=str(e))
    except InvalidCredentialsException as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/set-password")
async def set_password(
    password_data: PasswordSetRequest,
    current_user: User = Depends(get_current_user)
):
    """Définit un mot de passe pour l'utilisateur connecté"""
    try:
        await AuthService.set_password(current_user.id, password_data.password)
        return {"message": "Mot de passe défini avec succès"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Récupère les informations de l'utilisateur connecté"""
    return UserResponse.from_orm(current_user)


# DEPRECATED - Routes de compatibilité (à supprimer après migration)
@router.post("/register-or-login", response_model=AuthResponse, deprecated=True)
async def register_or_login_deprecated(auth_data: dict):
    """
    DEPRECATED: Utiliser /register ou /login à la place
    Cette route sera supprimée dans une version future
    """
    import warnings
    warnings.warn(
        "Cette route est dépréciée. Utilisez /register ou /login",
        DeprecationWarning
    )
    
    try:
        # Logique temporaire pour la rétrocompatibilité
        key_hash = auth_data.get("key_hash")
        device_hash = auth_data.get("device_hash", "unknown")
        
        if not key_hash:
            raise HTTPException(status_code=400, detail="key_hash requis")
            
        result = await AuthService.register_or_login(key_hash, device_hash)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))