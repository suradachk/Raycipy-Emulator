@echo off
echo [Raycipy-Emulator] Starting Database container in Docker...
docker compose up -d db
if %ERRORLEVEL% EQU 0 (
    echo.
    echo ==========================================================
    echo  MariaDB container is running on 127.0.0.1:3306!
    echo  Database: raycity_db (User: raycity, Pass: raycity123)
    echo  You can now run 'python main.py' to start the emulator.
    echo ==========================================================
) else (
    echo.
    echo [ERROR] Failed to start Docker DB. Ensure Docker Desktop is running.
)
pause
