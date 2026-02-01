@echo off
echo ============================================
echo  ECOFLOW - Odoo 17 + Docker
echo ============================================
echo.

REM Check Docker
docker version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker is not running!
    echo.
    echo 1. Start "Docker Desktop" from Start menu
    echo 2. Wait until the whale icon in system tray shows "Docker Desktop is running"
    echo 3. Run this script again: run-ecoflow.bat
    echo.
    pause
    exit /b 1
)

echo Docker is OK. Starting Odoo + PostgreSQL...
echo.

cd /d "%~dp0"
docker compose up -d

if errorlevel 1 (
    echo.
    echo [ERROR] docker compose failed. Check errors above.
    pause
    exit /b 1
)

echo.
echo ============================================
echo  SUCCESS - ECOFLOW is running!
echo ============================================
echo.
echo  Open in browser:  http://localhost:8069
echo.
echo  First time:
echo    1. Create a new database (name e.g. ecoflow, master password)
echo    2. Go to Apps ^> Update Apps List
echo    3. Search "EcoFlow" ^> Install
echo.
echo  To stop:  docker compose down
echo.
pause
