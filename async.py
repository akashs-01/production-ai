import asyncio
import time
from fastapi import FastAPI
import uvicorn

app = FastAPI(
    title="Async CRUD API",
)

async def call_gemini():
    print("Gemini started...")

    #imagine takes seconds to response
    await asyncio.sleep(5)

    print("Gemini finished...")

    return "Response from Gemini"

async def call_groq():
    print("groq started...")

    #imagine takes seconds to response
    await asyncio.sleep(5)

    print("groq finished...")

    return "Response from groq"

@app.get("/async")
async def asyncapi():
    start_time =time.time()
    results = await asyncio.gather(
        call_gemini(),
        call_groq()
    )
    end_time = time.time()
    print(f"Total time taken: {end_time - start_time}")
    return {
        "gemini": results[0],
        "groq": results[1],
        "total_time_taken": f"{end_time - start_time:.2f} seconds"
    }

if __name__ == "__main__":
    uvicorn.run(
        "async:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )