# Скрипт для разрешения порта 8080 в брандмауэре Windows
# Запустите от имени администратора!

Write-Host "Настройка брандмауэра для сайта Кот Хрустя..." -ForegroundColor Cyan

try {
    # Проверяем, запущен ли скрипт от администратора
    $isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    
    if (-not $isAdmin) {
        Write-Host "ОШИБКА: Скрипт должен быть запущен от имени администратора!" -ForegroundColor Red
        Write-Host "Щелкните правой кнопкой мыши и выберите 'Запуск от имени администратора'" -ForegroundColor Yellow
        pause
        exit
    }
    
    # Удаляем старое правило, если существует
    $existingRule = Get-NetFirewallRule -DisplayName "Кот Хрустя сайт" -ErrorAction SilentlyContinue
    if ($existingRule) {
        Remove-NetFirewallRule -DisplayName "Кот Хрустя сайт"
        Write-Host "Старое правило удалено" -ForegroundColor Yellow
    }
    
    # Создаем новое правило
    New-NetFirewallRule -DisplayName "Кот Хрустя сайт" `
        -Direction Inbound `
        -LocalPort 8080 `
        -Protocol TCP `
        -Action Allow `
        -Description "Разрешает доступ к сайту Кот Хрустя на порту 8080"
    
    Write-Host "" -ForegroundColor Green
    Write-Host "УСПЕШНО! Порт 8080 разрешен в брандмауэре" -ForegroundColor Green
    Write-Host "Теперь сайт доступен для всех устройств в сети!" -ForegroundColor Green
    Write-Host ""
    
} catch {
    Write-Host "ОШИБКА: $($_.Exception.Message)" -ForegroundColor Red
    pause
    exit 1
}

pause

