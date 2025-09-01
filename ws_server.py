from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
import asyncio
import json
import wave
import os
import secrets  # compare_digest para evitar timing attacks
from dotenv import load_dotenv

# --- Cargar .env ---
load_dotenv()
API_KEY = os.getenv("MY_API_KEY", "")
API_SECRET = os.getenv("MY_API_SECRET", "")

if not API_KEY or not API_SECRET:
    raise RuntimeError("Faltan MY_API_KEY o MY_API_SECRET en el entorno (.env)")

app = FastAPI()

@app.get("/")
async def index():
    html_content = """
    <html>
        <body>
            <h1>Servidor WebSocket Bot / AudioHook</h1>
            <p>Endpoints: /ws/bot, /ws/audiohook</p>
        </body>
    </html>
    """
    return HTMLResponse(html_content)

async def require_auth(websocket: WebSocket) -> bool:
    """
    Autenticación para WebSocket:
    - Primero intenta por headers: api_key / api_secret
    - Si no hay headers (p.ej. cliente navegador), usa query params ?api_key=...&api_secret=...
    """
    api_key = websocket.headers.get("api_key") or websocket.query_params.get("api_key")
    api_secret = websocket.headers.get("api_secret") or websocket.query_params.get("api_secret")

    ok = (
        api_key is not None and api_secret is not None
        and secrets.compare_digest(api_key, API_KEY)
        and secrets.compare_digest(api_secret, API_SECRET)
    )
    if not ok:
        # Importante: cerrar ANTES de accept() con 1008 (Policy Violation)
        await websocket.close(code=1008)
        return False
    return True

@app.websocket("/ws/bot")
async def websocket_bot(websocket: WebSocket):
    # Autenticación
    if not await require_auth(websocket):
        return

    # Si pasó auth, ahora sí aceptar
    await websocket.accept()
    print("Bot conectado")
    try:
        while True:
            data = await websocket.receive_text()
            print("Mensaje del bot:", data)
            await websocket.send_text(json.dumps({"response": "Recibido"}))
    except WebSocketDisconnect:
        print("Bot desconectado")

@app.websocket("/ws/audiohook")
async def websocket_audiohook(websocket: WebSocket):
    # Autenticación
    if not await require_auth(websocket):
        return

    await websocket.accept()
    print("Cliente AudioHook conectado")

    filename = "audio_panchubi.wav"
    wf = wave.open(filename, 'wb')
    wf.setnchannels(1)        # Mono
    wf.setsampwidth(2)        # 16-bit
    wf.setframerate(16000)    # 16 kHz

    try:
        while True:
            message = await websocket.receive_bytes()
            wf.writeframes(message)
            print(f"Audio recibido: {len(message)} bytes")
    except WebSocketDisconnect:
        print("Cliente AudioHook desconectado")
    finally:
        wf.close()
        print(f"Archivo guardado: {filename}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
