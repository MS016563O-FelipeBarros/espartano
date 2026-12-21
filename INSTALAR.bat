@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo.
echo   ESPARTANO - instalacao
echo   -----------------------
where python >nul 2>nul
if errorlevel 1 (
  echo   Falta o Python. Instale o Python 3.11 ou mais novo em https://www.python.org/downloads/
  echo   e marque "Add python.exe to PATH". Depois rode este INSTALAR.bat de novo.
  pause & exit /b 1
)
python "%~dp0espartano.py" instalar
echo.
pause
