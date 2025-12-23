# Script pour autoriser le port 8000 dans le firewall Windows
# Exécuter en tant qu'administrateur

Write-Host "🔥 Configuration du Firewall Windows pour GHOST API" -ForegroundColor Cyan
Write-Host ""

# Vérifier si le script est exécuté en tant qu'administrateur
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    Write-Host "❌ Ce script doit être exécuté en tant qu'administrateur" -ForegroundColor Red
    Write-Host ""
    Write-Host "Faites un clic droit sur PowerShell et sélectionnez 'Exécuter en tant qu'administrateur'" -ForegroundColor Yellow
    Write-Host "Puis exécutez: .\allow-firewall.ps1" -ForegroundColor Yellow
    exit 1
}

# Supprimer les règles existantes si elles existent
Write-Host "🧹 Nettoyage des anciennes règles..." -ForegroundColor Yellow
Remove-NetFirewallRule -DisplayName "GHOST API - Port 8000" -ErrorAction SilentlyContinue

# Créer une nouvelle règle pour autoriser le port 8000 (TCP)
Write-Host "✅ Création de la règle firewall pour le port 8000..." -ForegroundColor Green
New-NetFirewallRule -DisplayName "GHOST API - Port 8000" `
    -Direction Inbound `
    -Protocol TCP `
    -LocalPort 8000 `
    -Action Allow `
    -Profile Any `
    -Description "Autoriser les connexions entrantes sur le port 8000 pour GHOST API"

Write-Host ""
Write-Host "✅ Règle firewall créée avec succès!" -ForegroundColor Green
Write-Host ""
Write-Host "Le port 8000 est maintenant accessible depuis tous les appareils du réseau local" -ForegroundColor Cyan
Write-Host ""
Write-Host "Pour vérifier la règle:" -ForegroundColor Yellow
Write-Host "  Get-NetFirewallRule -DisplayName 'GHOST API - Port 8000'" -ForegroundColor Gray
Write-Host ""
Write-Host "Pour supprimer la règle:" -ForegroundColor Yellow
Write-Host "  Remove-NetFirewallRule -DisplayName 'GHOST API - Port 8000'" -ForegroundColor Gray
Write-Host ""
