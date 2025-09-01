# mock_genesys.py
import asyncio
import websockets
import json
import base64
import wave

async def mock_genesys():
    uri = "ws://localhost:8000/ws/audiohook"
    async with websockets.connect(uri) as ws:
        # 1. Iniciar sesión
        await ws.send(json.dumps({
            "type": "session.start",
            "sessionId": "mock-123"
        }))

        # 2. Enviar audio de prueba
        with wave.open("audio_panchubi.wav", "rb") as f:
            chunk_size = 320
            data = f.readframes(chunk_size)
            while data:
                b64 = base64.b64encode(data).decode("utf-8")
                await ws.send(json.dumps({
                    "type": "audio",
                    "audio": b64
                }))
                data = f.readframes(chunk_size)
                await asyncio.sleep(0.02)

        # 3. Cerrar sesión
        await ws.send(json.dumps({
            "type": "session.end"
        }))

        # 4. Escuchar respuestas del servidor
        async for reply in ws:
            print("Respuesta del servidor:", reply)

asyncio.run(mock_genesys())
