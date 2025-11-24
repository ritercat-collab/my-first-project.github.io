import http.server
import socketserver
import os
import sys

# Переходим в директорию скрипта
os.chdir(os.path.dirname(os.path.abspath(__file__)))

PORT = 8080

Handler = http.server.SimpleHTTPRequestHandler

try:
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        print(f"=" * 50)
        print(f"Сервер запущен на http://localhost:{PORT}")
        print(f"Рабочая директория: {os.getcwd()}")
        print(f"=" * 50)
        print("Нажмите Ctrl+C для остановки сервера")
        print(f"=" * 50)
        httpd.serve_forever()
except OSError as e:
    if "Address already in use" in str(e) or "уже используется" in str(e):
        print(f"Порт {PORT} уже занят. Попробуйте другой порт.")
        sys.exit(1)
    else:
        raise

