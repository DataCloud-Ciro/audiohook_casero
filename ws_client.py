# audiohook_mock.py
import asyncio
import websockets
import json
import os

API_KEY = os.getenv("MY_API_KEY", "supersecreta")
API_SECRET = os.getenv("MY_API_SECRET", "supersecretazo")

async def mock_audio_call():
    uri = "ws://localhost:8000/ws/audiohook"
    async with websockets.connect(
        uri,
        extra_headers={
            "X-API-Key": API_KEY,
            "X-API-Secret": API_SECRET
        }
    ) as websocket:
        # Simulamos un evento de inicio de llamada
        event = {
            "type": "conversation-start",
            "conversationId": "abc123",
            "caller": "+541112345678"
        }
        await websocket.send(json.dumps(event))
        print("Evento enviado:", event)

        # Simulamos audio en chunks
        for _ in range(5):
            fake_audio = os.urandom(3200)  # 3200 bytes ~ 100ms de audio 16kHz 16bit
            await websocket.send(fake_audio)
            print("Audio chunk enviado")

        # Opcional: terminar la llamada
        end_event = {"type": "conversation-end", "conversationId": "abc123"}
        await websocket.send(json.dumps(end_event))
        print("Evento de fin enviado")

        # Esperamos respuesta del servidor (si tu server responde algo en /ws/audiohook)
        try:
            response = await websocket.recv()
            print("Respuesta del servidor:", response)
        except websockets.exceptions.ConnectionClosedOK:
            print("Conexión cerrada por el servidor")

if __name__ == "__main__":
    asyncio.run(mock_audio_call())
