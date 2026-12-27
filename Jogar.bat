@echo off
cd /d "%~dp0"
where py >nul 2>&1
if not errorlevel 1 (
    py -3 main.py
    if errorlevel 1 pause
    exit /b
)
where python >nul 2>&1
if errorlevel 1 (
    echo Python 3 nao encontrado. Instale Python e pygame-ce conforme README.md.
    pause
    exit /b 1
)
python main.py
if errorlevel 1 pause
