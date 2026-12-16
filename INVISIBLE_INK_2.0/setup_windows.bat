@echo off
setlocal
cd /d "%~dp0"
echo ============================================================
echo  Invisible Ink 2.0 - Windows setup
echo ============================================================

set "PY="
where py >nul 2>nul
if not errorlevel 1 (
  for %%V in (3.12 3.11 3.10) do (
    if not defined PY (
      py -%%V -c "import sys" >nul 2>nul
      if not errorlevel 1 set "PY=py -%%V"
    )
  )
)
if not defined PY (
  python -c "import sys; sys.exit(0 if (3,10) <= sys.version_info[:2] <= (3,12) else 1)" >nul 2>nul
  if not errorlevel 1 set "PY=python"
)
if not defined PY (
  echo.
  echo [ERROR] Python 3.10, 3.11 or 3.12 was not found.
  echo TensorFlow does not support Python 3.13 or newer yet.
  echo Install Python 3.12 from https://www.python.org/downloads/ and tick
  echo "Add python.exe to PATH" during installation, then run this file again.
  pause
  exit /b 1
)
echo Using Python command: %PY%
%PY% --version

if exist ".venv\Scripts\python.exe" (
  echo Virtual environment already exists - reusing it.
) else (
  echo Creating virtual environment in .venv ...
  %PY% -m venv .venv
  if errorlevel 1 (
    echo [ERROR] Could not create the virtual environment.
    pause
    exit /b 1
  )
)

echo Upgrading pip ...
".venv\Scripts\python.exe" -m pip install --upgrade pip
echo Installing requirements (TensorFlow is large - this can take several minutes) ...
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
  echo.
  echo [ERROR] Installing the requirements failed. Check your internet connection and read the message above.
  pause
  exit /b 1
)

echo.
echo ============================================================
echo  Setup finished successfully.
echo  Next: double-click run_windows.bat to start the application.
echo ============================================================
pause
