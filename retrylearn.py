import asyncio
import random
import uvicorn
from fastapi import FastAPI, HTTPException

app = FastAPI()


async def fake_llm():

    # between 0 to 1
    random_number = random.random()

    # 70% chance of simulated failure
    if random_number < 0.7:
        raise Exception(
            "Temporary LLM error"
        )

    return "AI generated answer"

async def call_llm_with_retry():

    # total allowed attempts
    max_attempts = 3

    for attempt in range(1, max_attempts + 1):
        try:
            print(
                f"Calling LLM. "
                f"Attempt: {attempt}"
            )

            # Try calling the LLM
            result = await fake_llm()

            # Return on success
            return result
        except Exception as error:
            print(
                f"Attempt failed: {error}"
            )

            # if final attempt, stop retrying
            if attempt == max_attempts:
                print(
                    "All retry attempts failed. "
                )
                raise

            # wait before trying again
            print(
                "Waiting 2 seconds"
                "before retrying..."
            )
            await asyncio.sleep(2)


@app.get("/generate")
async def generate():

    try:
        result = await call_llm_with_retry ()

        # if successful
        return {
            "status": "success",
            "answer": result
        }

    except Exception as error:
        # if all 3 attempts fail, return HTTP error
        raise HTTPException(
            status_code=503,
            detail=(
                "LLM srvice temporarily"
                "unavailable after 3 attempts"
            )
        )

if __name__ == "__main__":
    uvicorn.run(
        "retrylearn:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )