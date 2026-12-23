@echo off
rem ESPARTANO-AUTORIA: Espartano · criado por Márcio Felipe Barros Medeiros · GitHub: https://github.com/MS016563O-FelipeBarros · Instagram: https://www.instagram.com/m.felipe_barros · Distribuído de forma gratuita.
chcp 65001 >nul
cd /d "%~dp0"
echo.
echo   ESPARTANO - instalacao
echo   Criado por Marcio Felipe Barros Medeiros - distribuido de forma gratuita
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
