import http.server
import socketserver
import json
import sqlite3
import smtplib
import os
import sys
import socket
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from urllib.parse import parse_qs, urlparse
from datetime import datetime

PORT = 8080
DB_FILE = 'messages.db'
EMAIL_TO = 'ritercat@gmail.com'

# Настройки SMTP для Gmail (можно изменить на другие)
SMTP_SERVER = 'smtp.gmail.com'
SMTP_PORT = 587
SMTP_USER = os.environ.get('SMTP_USER', '')  # Email отправителя
SMTP_PASSWORD = os.environ.get('SMTP_PASSWORD', '')  # Пароль приложения Gmail

# Инициализация базы данных
def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

# Сохранение сообщения в базу данных
def save_message(name, email, message):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO messages (name, email, message)
        VALUES (?, ?, ?)
    ''', (name, email, message))
    conn.commit()
    message_id = cursor.lastrowid
    conn.close()
    return message_id

# Отправка email
def send_email(name, email, message):
    """Отправляет email с сообщением формы"""
    if not SMTP_USER or not SMTP_PASSWORD:
        print("Предупреждение: SMTP настройки не заданы. Email не будет отправлен.")
        print("Установите переменные окружения SMTP_USER и SMTP_PASSWORD")
        return False
    
    try:
        msg = MIMEMultipart()
        msg['From'] = SMTP_USER
        msg['To'] = EMAIL_TO
        msg['Subject'] = f'Новое сообщение от {name} (Хрустяшечка Вкусняшечка)'
        
        body = f"""
Новое сообщение с сайта Кот Хрустя:

Имя: {name}
Email: {email}

Сообщение:
{message}

---
Отправлено: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        """
        
        msg.attach(MIMEText(body, 'plain', 'utf-8'))
        
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SMTP_USER, SMTP_PASSWORD)
        server.send_message(msg)
        server.quit()
        
        return True
    except Exception as e:
        print(f"Ошибка при отправке email: {e}")
        return False

# Получение всех сообщений из базы данных
def get_messages():
    """Получает все сообщения из базы данных"""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row  # Для доступа по имени колонки
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, name, email, message, created_at
        FROM messages
        ORDER BY created_at DESC
    ''')
    rows = cursor.fetchall()
    conn.close()
    
    messages = []
    for row in rows:
        messages.append({
            'id': row['id'],
            'name': row['name'],
            'email': row['email'],
            'message': row['message'],
            'created_at': row['created_at']
        })
    return messages

# Генерация HTML страницы админки
def generate_admin_page(messages):
    """Генерирует HTML страницу для просмотра сообщений"""
    messages_html = ''
    if messages:
        for msg in messages:
            messages_html += f'''
            <div class="message-card">
                <div class="message-header">
                    <div class="message-info">
                        <strong>{msg['name']}</strong>
                        <span class="message-email">{msg['email']}</span>
                    </div>
                    <div class="message-date">{msg['created_at']}</div>
                </div>
                <div class="message-text">{msg['message']}</div>
                <div class="message-id">ID: {msg['id']}</div>
            </div>
            '''
    else:
        messages_html = '<div class="no-messages">Пока нет сообщений</div>'
    
    html = f'''<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Сообщения - Кот Хрустя</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        .container {{
            max-width: 900px;
            margin: 0 auto;
            background: white;
            border-radius: 12px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            padding: 30px;
        }}
        h1 {{
            color: #333;
            margin-bottom: 10px;
            font-size: 28px;
        }}
        .stats {{
            color: #666;
            margin-bottom: 30px;
            font-size: 16px;
        }}
        .messages-container {{
            display: flex;
            flex-direction: column;
            gap: 20px;
        }}
        .message-card {{
            background: #f8f9fa;
            border-left: 4px solid #667eea;
            border-radius: 8px;
            padding: 20px;
            transition: transform 0.2s, box-shadow 0.2s;
        }}
        .message-card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        }}
        .message-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 12px;
            flex-wrap: wrap;
            gap: 10px;
        }}
        .message-info {{
            display: flex;
            flex-direction: column;
            gap: 4px;
        }}
        .message-info strong {{
            color: #333;
            font-size: 18px;
        }}
        .message-email {{
            color: #667eea;
            font-size: 14px;
        }}
        .message-date {{
            color: #999;
            font-size: 13px;
            white-space: nowrap;
        }}
        .message-text {{
            color: #555;
            line-height: 1.6;
            margin-bottom: 10px;
            white-space: pre-wrap;
            word-wrap: break-word;
        }}
        .message-id {{
            color: #aaa;
            font-size: 12px;
            margin-top: 8px;
        }}
        .no-messages {{
            text-align: center;
            color: #999;
            padding: 40px;
            font-size: 18px;
        }}
        .refresh-btn {{
            background: #667eea;
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 6px;
            cursor: pointer;
            font-size: 16px;
            margin-bottom: 20px;
            transition: background 0.2s;
        }}
        .refresh-btn:hover {{
            background: #5568d3;
        }}
        @media (max-width: 600px) {{
            .container {{
                padding: 20px;
            }}
            .message-header {{
                flex-direction: column;
                align-items: flex-start;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>📨 Сообщения с сайта Кот Хрустя</h1>
        <div class="stats">Всего сообщений: {len(messages)}</div>
        <button class="refresh-btn" onclick="location.reload()">🔄 Обновить</button>
        <div class="messages-container">
            {messages_html}
        </div>
    </div>
</body>
</html>'''
    return html

# Кастомный обработчик запросов
class CustomHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        """Обработка GET запросов"""
        if self.path == '/api/messages':
            # API для получения всех сообщений
            try:
                messages = get_messages()
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({
                    'success': True,
                    'messages': messages,
                    'count': len(messages)
                }).encode('utf-8'))
            except Exception as e:
                print(f"Ошибка при получении сообщений: {e}")
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({
                    'success': False,
                    'error': 'Ошибка при получении сообщений'
                }).encode('utf-8'))
        elif self.path == '/admin':
            # Страница админки для просмотра сообщений
            try:
                messages = get_messages()
                html = generate_admin_page(messages)
                self.send_response(200)
                self.send_header('Content-type', 'text/html; charset=utf-8')
                self.end_headers()
                self.wfile.write(html.encode('utf-8'))
            except Exception as e:
                print(f"Ошибка при генерации админки: {e}")
                self.send_response(500)
                self.end_headers()
        else:
            # Обычная обработка статических файлов
            super().do_GET()
    
    def do_POST(self):
        """Обработка POST запросов для формы"""
        if self.path == '/api/contact':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            try:
                # Парсим JSON данные
                data = json.loads(post_data.decode('utf-8'))
                name = data.get('name', '').strip()
                email = data.get('email', '').strip()
                message = data.get('message', '').strip()
                
                # Валидация
                if not name or not email or not message:
                    self.send_response(400)
                    self.send_header('Content-type', 'application/json')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    self.wfile.write(json.dumps({
                        'success': False,
                        'error': 'Все поля обязательны для заполнения'
                    }).encode('utf-8'))
                    return
                
                # Валидация email
                if '@' not in email or '.' not in email.split('@')[1]:
                    self.send_response(400)
                    self.send_header('Content-type', 'application/json')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    self.wfile.write(json.dumps({
                        'success': False,
                        'error': 'Некорректный email адрес'
                    }).encode('utf-8'))
                    return
                
                # Сохраняем в базу данных (работает всегда, независимо от email)
                try:
                    message_id = save_message(name, email, message)
                    print(f"Сообщение #{message_id} сохранено в базу данных")
                except Exception as e:
                    print(f"Ошибка при сохранении в БД: {e}")
                    self.send_response(500)
                    self.send_header('Content-type', 'application/json')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    self.wfile.write(json.dumps({
                        'success': False,
                        'error': 'Ошибка при сохранении сообщения'
                    }).encode('utf-8'))
                    return
                
                # Отправляем email (опционально, если настроено)
                email_sent = False
                if SMTP_USER and SMTP_PASSWORD:
                    email_sent = send_email(name, email, message)
                
                # Отправляем успешный ответ
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                response_data = {
                    'success': True,
                    'message': 'Сообщение успешно сохранено!'
                }
                if email_sent:
                    response_data['email_sent'] = True
                self.wfile.write(json.dumps(response_data).encode('utf-8'))
                
            except json.JSONDecodeError:
                self.send_response(400)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({
                    'success': False,
                    'error': 'Ошибка при обработке данных'
                }).encode('utf-8'))
            except Exception as e:
                print(f"Ошибка при обработке запроса: {e}")
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({
                    'success': False,
                    'error': 'Внутренняя ошибка сервера'
                }).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()
    
    def do_OPTIONS(self):
        """Обработка CORS preflight запросов"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def end_headers(self):
        """Добавляем CORS заголовки ко всем ответам"""
        self.send_header('Access-Control-Allow-Origin', '*')
        super().end_headers()

# Инициализация базы данных при запуске
init_db()
print("База данных инициализирована")

# Получение IP адресов для доступа из сети
def get_local_ip():
    """Получает локальный IP адрес"""
    try:
        # Подключаемся к внешнему адресу, чтобы узнать локальный IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "не определен"

# Запуск сервера
try:
    with socketserver.TCPServer(("", PORT), CustomHandler) as httpd:
        local_ip = get_local_ip()
        print("=" * 60)
        print("СЕРВЕР ЗАПУЩЕН И ДОСТУПЕН ДЛЯ ВСЕХ!")
        print("=" * 60)
        print(f"Локальный доступ:")
        print(f"  http://localhost:{PORT}")
        print(f"  http://127.0.0.1:{PORT}")
        print()
        print(f"Доступ из локальной сети:")
        print(f"  http://{local_ip}:{PORT}")
        print()
        print(f"Доступ из интернета:")
        print(f"  Используйте ваш внешний IP адрес (проверьте настройки роутера)")
        print()
        print("=" * 60)
        print(f"Рабочая директория: {os.getcwd()}")
        print(f"База данных: {DB_FILE}")
        print(f"Email получатель: {EMAIL_TO}")
        if SMTP_USER and SMTP_PASSWORD:
            print(f"Email отправка настроена: {SMTP_USER}")
        else:
            print("WARNING: Email отправка не настроена (установите SMTP_USER и SMTP_PASSWORD)")
        print("=" * 60)
        print("ВАЖНО: Убедитесь, что брандмауэр разрешает подключения на порт", PORT)
        print("=" * 60)
        print("Нажмите Ctrl+C для остановки сервера")
        print("=" * 60)
        httpd.serve_forever()
except OSError as e:
    if "Address already in use" in str(e) or "уже используется" in str(e):
        print(f"Порт {PORT} уже занят. Попробуйте другой порт.")
        sys.exit(1)
    else:
        raise

