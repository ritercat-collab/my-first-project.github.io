# Сайт Кот Хрустя

Веб-сайт для кота Хрустя с формой обратной связи, базой данных и отправкой email.

## Запуск сервера

### Базовый запуск (без отправки email)

```bash
python server.py
```

Сервер запустится на `http://localhost:8080`

### Настройка отправки email

Для отправки email на `ritercat@gmail.com` необходимо настроить SMTP:

#### Для Gmail:

1. Включите двухфакторную аутентификацию в вашем Google аккаунте
2. Создайте пароль приложения:
   - Перейдите в [Настройки аккаунта Google](https://myaccount.google.com/)
   - Безопасность → Двухэтапная аутентификация → Пароли приложений
   - Создайте новый пароль приложения для "Почта"

3. Установите переменные окружения:

**Windows (PowerShell):**
```powershell
$env:SMTP_USER="ваш_email@gmail.com"
$env:SMTP_PASSWORD="ваш_пароль_приложения"
python server.py
```

**Windows (CMD):**
```cmd
set SMTP_USER=ваш_email@gmail.com
set SMTP_PASSWORD=ваш_пароль_приложения
python server.py
```

**Linux/Mac:**
```bash
export SMTP_USER="ваш_email@gmail.com"
export SMTP_PASSWORD="ваш_пароль_приложения"
python server.py
```

#### Для других почтовых сервисов:

Измените настройки в `server.py`:
- `SMTP_SERVER` - адрес SMTP сервера
- `SMTP_PORT` - порт (обычно 587 для TLS или 465 для SSL)

## База данных

Все сообщения из формы сохраняются в базу данных SQLite `messages.db`.

Структура таблицы:
- `id` - уникальный идентификатор
- `name` - имя отправителя
- `email` - email отправителя
- `message` - текст сообщения
- `created_at` - дата и время создания

## Структура проекта

- `index.html` - главная страница
- `styles.css` - стили
- `script.js` - JavaScript для интерактивности
- `server.py` - сервер с API и обработкой формы
- `messages.db` - база данных SQLite (создается автоматически)
- `images/` - папка с изображениями

## API

### POST /api/contact

Отправка сообщения через форму.

**Тело запроса (JSON):**
```json
{
  "name": "Имя",
  "email": "email@example.com",
  "message": "Текст сообщения"
}
```

**Ответ (успех):**
```json
{
  "success": true,
  "message": "Сообщение успешно отправлено!",
  "email_sent": true
}
```

**Ответ (ошибка):**
```json
{
  "success": false,
  "error": "Описание ошибки"
}
```

