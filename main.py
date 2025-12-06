# VerseKit — YouTube Auto-Organizer (PWA-ready)
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
import os

app = FastAPI()

# Отдаём статику (иконки)
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def home():
    return HTMLResponse('''
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>VerseKit</title>
        <meta name="description" content="Ваш архив. Умный. За 3 клика.">
        <link rel="manifest" href="/manifest.json">
        <meta name="theme-color" content="#D4AF37">
        <link rel="apple-touch-icon" href="/static/icon-192.png">
        <link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=PT+Serif&display=swap" rel="stylesheet">
        <style>
            body { background: #0B0B1A; color: white; font-family: 'PT Serif', serif; text-align: center; padding: 10vh; margin: 0; }
            .btn { background: linear-gradient(135deg, #D4AF37, #B8860B); color: white; border: none; padding: 14px 28px; margin: 20px 0; border-radius: 8px; text-decoration: none; display: inline-block; font-size: 18px; }
            h1 { font-family: 'Bebas Neue', sans-serif; font-size: 2.5em; }
        </style>
    </head>
    <body>
        <h1>Ваш архив. Умный. За 3 клика.</h1>
        <p>Подключите YouTube — и получите плейлисты, каталог, порядок.<br>Без кода. Без настроек.</p>
        <a href="/connect" class="btn">✨ Подключить YouTube</a>
        <p><small>VerseKit © 2025 — Хаос стал поэзией.</small></p>
    </body>
    </html>
    ''')

@app.get("/manifest.json")
async def manifest():
    return JSONResponse({
        "name": "VerseKit",
        "short_name": "VerseKit",
        "description": "Автоматическая каталогизация YouTube-канала",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#0B0B1A",
        "theme_color": "#D4AF37",
        "icons": [
            {"src": "/static/icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "/static/icon-512.png", "sizes": "512x512", "type": "image/png"}
        ]
    })

# === OAuth ===
CLIENT_SECRETS_FILE = "client_secrets.json"
SCOPES = ["https://www.googleapis.com/auth/youtube"]
REDIRECT_URI = os.getenv("REDIRECT_URI", "https://versekit.up.railway.app/auth/callback")

@app.get("/connect")
async def connect():
    if not os.path.exists(CLIENT_SECRETS_FILE):
        return HTMLResponse("❌ Файл client_secrets.json не найден", status_code=500)
    flow = Flow.from_client_secrets_file(CLIENT_SECRETS_FILE, scopes=SCOPES, redirect_uri=REDIRECT_URI)
    auth_url, _ = flow.authorization_url(prompt="consent")
    return f'<meta http-equiv="refresh" content="0;url={auth_url}">'

@app.get("/auth/callback")
async def auth_callback(code: str = None):
    if not code:
        return HTMLResponse("❌ Не получен код", status_code=400)
    flow = Flow.from_client_secrets_file(CLIENT_SECRETS_FILE, scopes=SCOPES, redirect_uri=REDIRECT_URI)
    flow.fetch_token(code=code)
    credentials = flow.credentials
    youtube = build("youtube", "v3", credentials=credentials)

    # Просто показываем успех (в будущем — создание плейлистов)
    return HTMLResponse('''
    <html><body style="background:#0B0B1A;color:white;text-align:center;padding:20vh">
        <div style="font-size:48px">✨</div>
        <h2>Порядок создан!</h2>
        <p>Скоро появятся плейлисты: «Ахматова», «Природа», «Серебряный век»...</p>
        <a href="https://youtube.com" style="display:inline-block;background:#D4AF37;padding:12px 24px;text-decoration:none;color:#000;border-radius:4px">Открыть YouTube</a>
    </body></html>
    ''')
