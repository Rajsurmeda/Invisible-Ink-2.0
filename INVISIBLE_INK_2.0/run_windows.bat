@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo [ERROR] The virtual environment was not found.
  echo Please double-click setup_windows.bat first.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -c "import streamlit, PIL, numpy, cryptography, sklearn" >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Required packages are missing. Please run setup_windows.bat again.
  pause
  exit /b 1
)
echo Starting Invisible Ink 2.0 ... your browser will open automatically.
echo Keep this window open while using the app. Press Ctrl+C here to stop it.
".venv\Scripts\python.exe" -m streamlit run app.py
pause
