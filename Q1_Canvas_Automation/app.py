import asyncio
import json
import random

from pathlib import Path
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse

app = FastAPI(title="Frugal Testing Canvas Automation")

BASE_DIR = Path(__file__).resolve().parent


@app.get("/")
async def home():
    return FileResponse(BASE_DIR / "canvas.html")


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "service": "Canvas Automation"
    }


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):

    await websocket.accept()

    balance = 1000.0
    counter = 0

    try:
        while True:

            counter += 1

            active = counter % 2 == 0
            balance += random.choice([-5, 5, 10])

            message = {
                "active": active,
                "balance": balance,
                "sequence": counter
            }

            await websocket.send_text(json.dumps(message))

            await asyncio.sleep(1)

    except WebSocketDisconnect:
        print("Client disconnected")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000
    )