from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
import asyncio
import json
import wave
import base64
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

    filename = "audio_realtime.wav"
    wf = wave.open(filename, 'wb')
    wf.setnchannels(1)        # Mono
    wf.setsampwidth(2)        # 16-bit
    wf.setframerate(16000)    # 16 kHz

    try:
        while True:
            # Recibimos JSON con base64
            data = await websocket.receive_text()
            msg = json.loads(data)

            if msg.get("type") == "audio":
                audio_b64 = msg.get("audio")
                if audio_b64:
                    audio_bytes = base64.b64decode(audio_b64)
                    wf.writeframes(audio_bytes)
                    print(f">> Audio chunk recibido: {len(audio_bytes)} bytes")
            
            elif msg.get("type") == "session.start":
                print(f">> Inicio de sesión: {msg.get('sessionId')}")
                await websocket.send_text(json.dumps({"type": "session.started"}))

            elif msg.get("type") == "session.end":
                print(">> Sesión finalizada")
                await websocket.send_text(json.dumps({"type": "session.ended"}))
                break

    except WebSocketDisconnect:
        print("Cliente AudioHook desconectado")

    finally:
        wf.close()
        print(f"Archivo de audio guardado en {filename}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
