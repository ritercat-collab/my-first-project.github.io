# Скрипт для запуска сервера с настройкой email (PowerShell)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Настройка отправки email для сайта Кот Хрустя" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Запрашиваем данные
$smtpUser = Read-Host "Введите ваш Gmail адрес (отправитель)"
$smtpPassword = Read-Host "Введите пароль приложения Gmail (16 символов)" -AsSecureString

# Конвертируем SecureString в обычную строку
$BSTR = [System.Runtime.InteropServices.Marshal]::SecureStringToBSTR($smtpPassword)
$plainPassword = [System.Runtime.InteropServices.Marshal]::PtrToStringAuto($BSTR)

# Устанавливаем переменные окружения
$env:SMTP_USER = $smtpUser
$env:SMTP_PASSWORD = $plainPassword

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "Запуск сервера..." -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

# Переходим в директорию скрипта
Set-Location $PSScriptRoot

# Запускаем сервер
python server.py

