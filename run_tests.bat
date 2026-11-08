@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo [TESTS] Verification des modules MetaChess et du moteur Stockfish...
python test_metachess.py
if %ERRORLEVEL% EQU 0 (
    echo [OK] Tous les tests MetaChess sont valides.
    exit /b 0
) else (
    echo [ERREUR] Echec des tests MetaChess.
    exit /b 1
)
