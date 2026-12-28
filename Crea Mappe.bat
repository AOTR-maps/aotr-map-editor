@echo off
title Crea mappe - Age of the Ring
cd /d "%~dp0generatore mappe"
set "PY=python"
if exist "..\python\python.exe" set "PY=..\python\python.exe"
"%PY%" -c "import numpy,scipy,PIL" 2>nul
if errorlevel 1 (
  echo Servono Python 3.10 o piu recente e alcuni componenti. Per installarli:
  echo   python -m pip install -r ..\requirements.txt
  pause
  exit /b 1
)
"%PY%" editor.py %*
pause
