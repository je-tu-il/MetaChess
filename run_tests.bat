@echo off
chcp 65001 >nul
echo [TESTS] Verification syntaxique modules MetaChess...
python -m py_compile "%~dp0metachess_pipeline.py"
python -m py_compile "%~dp0chess_vision.py"
python -m py_compile "%~dp0stockfish_engine.py"
echo [OK] Verification terminee.
exit /b 0
