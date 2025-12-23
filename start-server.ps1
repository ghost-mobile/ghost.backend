# Script pour démarrer le serveur GHOST API sur Windows
# S'assure que le serveur écoute sur 0.0.0.0:8000

Write-Host "👻 GHOST Backend - Démarrage du serveur" -ForegroundColor Cyan
Write-Host ""

# Vérifier si Python est installé
$pythonCmd = Get-Command python -ErrorAction SilentlyContinue
if (-not $pythonCmd) {
    Write-Host "❌ Python n'est pas installé ou n'est pas dans le PATH" -ForegroundColor Red
    Write-Host "Veuillez installer Python 3.8+ depuis https://python.org" -ForegroundColor Yellow
    exit 1
}

# Afficher la version de Python
$pythonVersion = python --version
Write-Host "✅ Python trouvé: $pythonVersion" -ForegroundColor Green
Write-Host ""

# Vérifier si le fichier .env existe
if (-not (Test-Path ".env")) {
    Write-Host "⚠️  Fichier .env non trouvé" -ForegroundColor Yellow
    Write-Host "Assurez-vous que le fichier .env existe avec la configuration correcte" -ForegroundColor Yellow
    Write-Host ""
}

# Vérifier si l'environnement virtuel existe
if (-not (Test-Path "venv")) {
    Write-Host "📦 Création de l'environnement virtuel..." -ForegroundColor Yellow
    python -m venv venv
    Write-Host "✅ Environnement virtuel créé" -ForegroundColor Green
    Write-Host ""
}

# Activer l'environnement virtuel
Write-Host "🔧 Activation de l'environnement virtuel..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"

# Installer les dépendances
Write-Host "📦 Installation des dépendances..." -ForegroundColor Yellow
pip install -r requirements.txt --quiet
Write-Host "✅ Dépendances installées" -ForegroundColor Green
Write-Host ""

# Obtenir l'adresse IP locale
$ipAddress = (Get-NetIPAddress -AddressFamily IPv4 -InterfaceAlias "Wi-Fi*","Ethernet*" | Where-Object {$_.IPAddress -like "192.168.*"} | Select-Object -First 1).IPAddress

Write-Host "🚀 Démarrage du serveur GHOST API..." -ForegroundColor Cyan
Write-Host ""
Write-Host "📍 URLs d'accès:" -ForegroundColor White
Write-Host "   Local:   http://localhost:8000" -ForegroundColor Gray
Write-Host "   Réseau:  http://${ipAddress}:8000" -ForegroundColor Gray
Write-Host "   API:     http://${ipAddress}:8000/api" -ForegroundColor Gray
Write-Host "   Docs:    http://${ipAddress}:8000/docs" -ForegroundColor Gray
Write-Host ""
Write-Host "⚠️  Si vous ne pouvez pas accéder depuis un autre appareil:" -ForegroundColor Yellow
Write-Host "   1. Exécutez .\allow-firewall.ps1 en tant qu'administrateur" -ForegroundColor Gray
Write-Host "   2. Vérifiez que votre appareil est sur le même réseau WiFi" -ForegroundColor Gray
Write-Host ""
Write-Host "Pour arrêter le serveur, appuyez sur Ctrl+C" -ForegroundColor Yellow
Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor DarkGray
Write-Host ""

# Démarrer le serveur avec uvicorn directement
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
