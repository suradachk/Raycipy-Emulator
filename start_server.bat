@echo off
title Raycity Emulator Server
echo ==========================================================
echo       Raycity 1.325 Python Server Emulator
echo ==========================================================
echo Starting emulator server...
python main.py
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [NOTE] If port 80 failed to bind:
    echo  - Please right-click this batch file and select 'Run as administrator'.
    echo  - Or run both DB and Server in Docker: 'start_all_docker.bat'.
    pause
)
