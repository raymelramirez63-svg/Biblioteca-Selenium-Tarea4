@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Primero instala el entorno siguiendo el README.
 pause
 exit /b 1
)
".venv\Scripts\python.exe" -m pytest %*
set "test_result=%errorlevel%"
echo.
echo Reporte: reports\latest\reporte.html
pause
exit /b %test_result%
