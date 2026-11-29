@echo off
title Raycity Full Stack (Docker)
echo ==========================================================
echo    Starting Raycity DB + Emulator Server via Docker
echo ==========================================================
docker compose up -d
if %ERRORLEVEL% EQU 0 (
    echo.
    echo ==========================================================
    echo  All containers started successfully!
    echo  - Database: MariaDB on port 3306
    echo  - HTTP:     Port 80 (serverlist.xml)
    echo  - Login:    Port 2180 (TCP / UDP)
    echo  - Game:     Port 2181 (TCP / UDP)
    echo ==========================================================
    echo.
    echo Viewing logs (Press Ctrl+C to detach):
    docker compose logs -f emulator
) else (
    echo [ERROR] Failed to start Docker compose stack.
    pause
)
