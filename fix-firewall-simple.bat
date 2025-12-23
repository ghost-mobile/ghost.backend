@echo off
echo ========================================
echo GHOST API - Configuration Firewall
echo ========================================
echo.
echo Cette commande va autoriser le port 8000
echo pour que votre mobile puisse se connecter
echo.
echo IMPORTANT: Executez ce fichier en tant qu'administrateur
echo (Clic droit -> Executer en tant qu'administrateur)
echo.
pause

netsh advfirewall firewall delete rule name="GHOST API - Port 8000" >nul 2>&1

netsh advfirewall firewall add rule name="GHOST API - Port 8000" dir=in action=allow protocol=TCP localport=8000

echo.
echo ========================================
echo Regle firewall creee avec succes!
echo ========================================
echo.
echo Le port 8000 est maintenant accessible
echo depuis tous les appareils du reseau
echo.
echo Vous pouvez maintenant tester l'upload
echo depuis votre mobile
echo.
pause
