@echo off
chcp 65001 >nul
title Ray-Ban Meta AI Suite
echo ====================================================
echo   1. MetaChess Pipeline (Stockfish POV)
echo   2. Nod-to-WhatsApp (Voice trigger)
echo ====================================================
set /p opt="Choix (1 ou 2) : "
if "%opt%"=="1" python "%~dp0metachess_pipeline.py"
if "%opt%"=="2" python "%~dp0project1_nod_whatsapp\main.py"
pause
