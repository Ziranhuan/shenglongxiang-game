@echo off
chcp 65001 >nul
set PYTHONUTF8=1
cd /d "%~dp0"

REM Use pythonw.exe (no console window) from venv if available
if exist "%~dp0venv\Scripts\pythonw.exe" (
  start "" "%~dp0venv\Scripts\pythonw.exe" main.py
  exit /b
)

REM Fallback to system python.exe with console for error visibility
python main.py
if errorlevel 1 (
  echo.
  echo ============================================
  echo Game failed to start
  echo ============================================
  echo Please make sure:
  echo   1. Python 3.10+, Pillow, pywebview and Edge WebView2 are installed
  echo   2. venv exists: venv\Scripts\pythonw.exe
  echo.
  echo Try manually:
  echo   python -m pip install -r requirements.txt
  echo   venv\Scripts\pythonw.exe main.py
  echo.
  pause
)
