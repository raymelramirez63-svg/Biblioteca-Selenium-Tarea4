@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Primero instala el entorno siguiendo el README.
 pause
 exit /b 1
)
echo Abre http://127.0.0.1:5000 en Chrome.
".venv\Scripts\python.exe" app.py
pause
