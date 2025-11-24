@echo off
chcp 65001 >nul
echo ========================================
echo Настройка отправки email для сайта Кот Хрустя
echo ========================================
echo.
echo Введите ваш Gmail адрес (отправитель):
set /p SMTP_USER="Email: "
echo.
echo Введите пароль приложения Gmail (16 символов):
set /p SMTP_PASSWORD="Пароль приложения: "
echo.
echo ========================================
echo Запуск сервера...
echo ========================================
echo.

set SMTP_USER=%SMTP_USER%
set SMTP_PASSWORD=%SMTP_PASSWORD%

cd /d "%~dp0"
python server.py

pause

