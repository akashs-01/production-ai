import uvicorn
import asyncio
from fastapi import FastAPI, WebSocket
from fastapi.responses import HTMLResponse

app=FastAPI()

@app.get("/")
async def home():
    return HTMLResponse("""
    <!DOCTYPE html>
    <html>
        <head>
            <title>WebSocket Chat</title>
        </head>
        <body>
            <h1>WebSocket Chat</h1>
            <textarea id="chatLog" cols="100" rows="20" readonly></textarea><br>
            <input type="text" id="messageInput" placeholder="Type a message..." />
            <button onclick="sendMessage()">Send</button>

            <script>
                const chatLog = document.getElementById('chatLog');
                const messageInput = document.getElementById('messageInput');
                const ws = new WebSocket("ws://localhost:8000/ws/chat");

                ws.onmessage = function(event) {
                    chatLog.value += event.data + '\\n';
                };

                function sendMessage() {
                    const message = messageInput.value;
                    ws.send(message);
                    messageInput.value = '';
                }
            </script>
        </body>
    </html>
    """)

@app.websocket("/ws/chat")
async def chat(websocket: WebSocket):
    await websocket.accept()
    while True:
        message = await websocket.receive_text()
        await websocket.send_text(
            "Message received!"
        )

        await asyncio.sleep(1)

        await websocket.send_text(
            "AI is thinking..."
        )

        await asyncio.sleep(2)

        await websocket.send_text(
            f"AI answer for: {message}"
        )

if __name__ == "__main__":
    uvicorn.run(
        "websocketslearn:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )