from fastapi import APIRouter, UploadFile, File, HTTPException, Form, Request
from fastapi.responses import JSONResponse
import os
import uuid
from pathlib import Path
import shutil
import mimetypes

router = APIRouter(prefix="/media", tags=["media"])

# Dossier pour stocker les fichiers uploadés
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# Types de fichiers autorisés
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/jpg", "image/png", "image/gif", "image/webp"}
ALLOWED_VIDEO_TYPES = {"video/mp4", "video/mpeg", "video/quicktime", "video/webm", "video/x-msvideo"}
ALLOWED_TYPES = ALLOWED_IMAGE_TYPES | ALLOWED_VIDEO_TYPES

# Extensions autorisées (fallback si content_type n'est pas fiable)
ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.mp4', '.mpeg', '.mov', '.webm', '.avi'}

# Taille maximale des fichiers (10MB)
MAX_FILE_SIZE = 10 * 1024 * 1024


@router.post("/upload")
async def upload_media(request: Request):
    """Upload un fichier média (image ou vidéo)"""
    
    print(f"📤 Upload reçu - Headers:")
    print(f"   - Content-Type: {request.headers.get('content-type')}")
    print(f"   - Content-Length: {request.headers.get('content-length')}")
    
    try:
        # Essayer de lire le form data
        form = await request.form()
        print(f"   - Form keys: {list(form.keys())}")
        
        if 'file' not in form:
            print(f"❌ Pas de fichier 'file' dans le form. Keys disponibles: {list(form.keys())}")
            raise HTTPException(
                status_code=422,
                detail=f"Aucun fichier trouvé. Keys reçues: {list(form.keys())}"
            )
        
        file = form['file']
        print(f"   - File type: {type(file)}")
        print(f"   - File: {file}")
        
        # Vérifier que c'est bien un UploadFile
        if not hasattr(file, 'filename'):
            raise HTTPException(
                status_code=422,
                detail=f"Le champ 'file' n'est pas un fichier valide: {type(file)}"
            )
        
        print(f"   - Filename: {file.filename}")
        print(f"   - Content-Type: {file.content_type}")
        
        # Lire le contenu
        file_content = await file.read()
        print(f"   - Size: {len(file_content)} bytes")
        
        if len(file_content) == 0:
            raise HTTPException(
                status_code=422,
                detail="Le fichier est vide"
            )
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Erreur lors de la lecture: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=422,
            detail=f"Erreur lors de la lecture du fichier: {str(e)}"
        )
    
    # Revenir au début du fichier pour la suite
    await file.seek(0)
    
    # Gérer le cas où filename est None ou vide (cas web)
    if not file.filename:
        print("⚠️  Pas de filename fourni, génération automatique...")
        # Deviner l'extension depuis le content_type
        if file.content_type:
            extension = mimetypes.guess_extension(file.content_type) or '.jpg'
        else:
            extension = '.jpg'
        file.filename = f"upload_{uuid.uuid4()}{extension}"
        print(f"   - Filename généré: {file.filename}")
    
    # Vérifier l'extension du fichier
    file_extension = Path(file.filename).suffix.lower() if file.filename else ''
    print(f"   - Extension: {file_extension}")
    
    # Vérifier le type de fichier (soit par content_type, soit par extension)
    is_valid_content_type = file.content_type in ALLOWED_TYPES if file.content_type else False
    is_valid_extension = file_extension in ALLOWED_EXTENSIONS
    
    print(f"   - Content-Type valide: {is_valid_content_type}")
    print(f"   - Extension valide: {is_valid_extension}")
    
    if not is_valid_content_type and not is_valid_extension:
        print(f"❌ Type de fichier non autorisé:")
        print(f"   Content-Type: {file.content_type}")
        print(f"   Extension: {file_extension}")
        print(f"   Types acceptés: {ALLOWED_TYPES}")
        print(f"   Extensions acceptées: {ALLOWED_EXTENSIONS}")
        raise HTTPException(
            status_code=400,
            detail=f"Type de fichier non autorisé. Content-Type: {file.content_type}, Extension: {file_extension}"
        )
    
    # Si le content_type n'est pas valide mais l'extension l'est, deviner le content_type
    if not is_valid_content_type and is_valid_extension:
        guessed_type = mimetypes.guess_type(file.filename)[0]
        print(f"⚠️  Content-Type invalide, utilisation de l'extension. Type deviné: {guessed_type}")
        # On continue quand même car l'extension est valide
    
    # Vérifier la taille du fichier (on a déjà lu le contenu plus haut)
    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="Fichier trop volumineux. Taille maximale: 10MB"
        )
    
    # Générer un nom de fichier unique
    file_extension = Path(file.filename).suffix
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = UPLOAD_DIR / unique_filename
    
    try:
        # Sauvegarder le fichier SANS AUCUNE MODIFICATION
        # Le fichier est écrit tel qu'il a été reçu, sans compression ni redimensionnement
        with open(file_path, "wb") as buffer:
            buffer.write(file_content)
        
        print(f"✅ Fichier sauvegardé SANS MODIFICATION: {file_path}")
        print(f"   Taille originale préservée: {len(file_content)} bytes")
        print(f"   Aucune compression appliquée")
        print(f"   Aucun redimensionnement appliqué")
        
        # Retourner l'URL du fichier
        file_url = f"/uploads/{unique_filename}"
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "url": file_url,
                "filename": unique_filename,
                "size": len(file_content),
                "type": file.content_type
            }
        )
        
    except Exception as e:
        # Nettoyer en cas d'erreur
        if file_path.exists():
            file_path.unlink()
        
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de l'upload: {str(e)}"
        )

@router.delete("/delete/{filename}")
async def delete_media(filename: str):
    """Supprime un fichier média"""
    
    file_path = UPLOAD_DIR / filename
    
    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Fichier non trouvé"
        )
    
    try:
        file_path.unlink()
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "message": "Fichier supprimé avec succès"
            }
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la suppression: {str(e)}"
        )