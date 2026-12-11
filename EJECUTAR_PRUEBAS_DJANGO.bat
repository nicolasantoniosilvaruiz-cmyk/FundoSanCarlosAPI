@echo off
setlocal
cd /d "%~dp0django"
if not exist ".venv\Scripts\python.exe" (
    echo Falta el entorno virtual de Django. Ejecuta primero INICIAR_WEB.bat para prepararlo.
    pause
    exit /b 1
)
set "DJANGO_SETTINGS_MODULE=config.settings"
set "DB_ENGINE=sqlite"
set "DJANGO_PUBLIC_ORIGIN="
set "ESP32_TOKEN="
echo Ejecutando pruebas reales en una base de datos de prueba independiente.
".venv\Scripts\python.exe" manage.py test -v 2 --noinput
set "resultadoPruebas=%ERRORLEVEL%"
echo Codigo de salida: %resultadoPruebas%
pause
exit /b %resultadoPruebas%
