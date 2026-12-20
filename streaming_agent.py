from fastapi import FastAPI
import asyncio
from fastapi.responses import StreamingResponse
import uvicorn

app = FastAPI(
    title="Streaming Agent API",
)

async def run_agent():
    steps = [
        "Understanding the problem...", 
        "Searching for relevant information...",
        "Calling external tool...",
        "Analyzing tool result...",
        "Generating final answer..."
    ]

    for step in steps:
        await asyncio.sleep(1)  # Simulate delay
        yield f"data: {step}\n\n"

    yield (
        "data: Final answer: "
        "Here is what I found.\n\n"
    )

@app.get("/agent-stream")
async def stream_response():
    return StreamingResponse(
        run_agent(),
        media_type="text/event-stream"
        )

if __name__ == "__main__":
    uvicorn.run(
        "streaming_agent:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )