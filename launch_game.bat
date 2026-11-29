@echo off
cd /d "%~dp0RayCity"
title Raycity Game Client Launcher
echo ==========================================================
echo               Raycity Client Launcher
echo ==========================================================
echo Starting Raycity-local.exe...
start "" "%~dp0RayCity\Raycity-local.exe"
timeout /t 2 /nobreak >nul
