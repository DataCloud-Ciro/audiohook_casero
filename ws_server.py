from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
import asyncio
import json
import wave
import os

app = FastAPI()

@app.get("/")
async def index():
    html_content = """
    <html>
        <body>
            <h1>Servidor WebSocket Bot / AudioHook</h1>
        </body>
    </html>
    """
    return HTMLResponse(html_content)

@app.websocket("/ws/bot")
async def websocket_bot(websocket: WebSocket):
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
    await websocket.accept()
    print("Cliente AudioHook conectado")

    # Creamos un archivo WAV único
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
    uvicorn.run(app, host="0.0.0.0", port=8000)
