@echo off
cd /d "%~dp0"
echo Запуск сервера из директории: %CD%
echo.
python -m http.server 8080
pause

