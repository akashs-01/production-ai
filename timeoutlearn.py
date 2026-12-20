import asyncio
import uvicorn
from fastapi import FastAPI, HTTPException

app = FastAPI()

async def slow_llm():

    # 10 seconds llm call
    await asyncio.sleep(10)

    return "AI response"

@app.get("/timeout-example")
async def timeout_example():
    try:
        # wait max 5 seconds
        result = await asyncio.wait_for(
            slow_llm(),
            timeout=5
        )

        return {
            "answer": result
        }
    except asyncio.TimeoutError:
        raise HTTPException(
            status_code=504,
            detail="LLM request timed out"
        )

if __name__ == "__main__":
    uvicorn.run(
        "timeoutlearn:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )