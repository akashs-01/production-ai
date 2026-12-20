import asyncio
import uvicorn
from fastapi import FastAPI
from fastapi.responses import StreamingResponse

app = FastAPI(
    title="Streaming SSE API",
)

async def generate_tokens():
    tokens = [
        "Machine",
        "learning",
        "allows",
        "data."
    ]

    for token in tokens:
        await asyncio.sleep(2)  # Simulate delay
        yield f"data: {token}\n\n"

@app.get("/stream")
async def stream_response():
    return StreamingResponse(
        generate_tokens(),
        media_type="text/event-stream"
        )

if __name__ == "__main__":
    uvicorn.run(
        "streaming_sse:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )