import random
import time
import uvicorn

from fastapi import FastAPI, HTTPException

app = FastAPI(
    title="Circuit Breaker API",
    description="Simple FastAPI",
    version="1.0.0"
)

# state

#count of consecutive failures
failure_count = 0

# when circuit opened
circuit_opened_at = None

# open circuit after 3 consecutive failures
FAILURE_THRESHOLD = 3

# wait 10 seconds before allowing another test request
RECOVERY_TIME = 10

# fake llm
async def fake_llm():
    # random 0 to 1
    random_number = random.random()

    print(
        f"Random number: {random_number}"
    )

    #simulate 70% chance of failure
    if random_number < 0.7:
        raise Exception(
            "Temporary LLm service error"
        )

    return "AI generated the answer"

# circuit breaker fun

async def call_llm_with_circuit_breaker():
    global failure_count
    global circuit_opened_at

    # step 1
    # check whether open
    if circuit_opened_at is not None:
        # calculate how long
        elapsed_time = (
            time.time() - circuit_opened_at
        )

        # recovery time not finished
        if elapsed_time < RECOVERY_TIME:
            #calculate remaining time
            remaining_time = (
                RECOVERY_TIME - elapsed_time
            )

            print("Circuit is OPEN")

            # Do not call LLM
            raise Exception(
                f"Circuit is OPEN",
                f"Try again after "
                f"{remaining_time:.1f} seconds."
            )

        # Recovery time has finished

        print(
            "Recovery time finished."
        )

        print("Testing LLM service again.")

        # Allow one test request, HALF-OPEN state
        circuit_opened_at = None

        failure_count = 0

    # step 2
    # Try calling external LLM service

    try:
        print("Calling LLM...")

        result = await fake_llm()

        # SUCCESS

        print(
            "LLM call successful."
        )

        # Reset failure counter
        failure_count = 0

        # Make sure circuit is closed
        circuit_opened_at = None

        return result


    # step 3
    except Exception as error:
        # Increase failure count
        failure_count += 1

        print(
            f"LLM call failed"
        )

        print(
            f"Failure count: "
            f"{failure_count}"
        )

        # Open circuit after threshold

        if (
            failure_count >= FAILURE_THRESHOLD
        ):
            circuit_opened_at = time.time()

            print(
                "Failure threshold reached."
            )

            print(
                "Circuit is now OPEN."
            )

        # re-raise original error
        raise error

# AI Route
@app.get("/generate")
async def generate():

    try:
        # Call LLM through circuit breaker protection
        result = (
            await call_llm_with_circuit_breaker()
        )

        return {
            "status": "success",
            "answer": result
        }

    except Exception as error:

        # Circuit is currently OPEN
        if circuit_opened_at is not None:
            raise HTTPException(
                status_code=503,
                detail=str(error)
            )

        # Normal LLM failure
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# Check Circuit Status
@app.get("/circuit-status")
async def circuit_status():


    if circuit_opened_at is not None:
        # calculate how long
        elapsed_time = (
            time.time() - circuit_opened_at
        )
        
        remaining_time = max(
            0,
            RECOVERY_TIME - elapsed_time
        )

        return {
            "circuit": "OPEN",
            "failure_count":
            failure_count,
            "recovery_in_seconds":
            round(remaining_time, 2)
        }

    return {
        "circuit": "CLOSED",
        "failure_count":
        failure_count
    }


# optional reset route
@app.post("/reset-circuit")
async def reset_circuit():
    global failure_count
    global circuit_opened_at

    failure_count=0
    circuit_opened_at=None

    return {
        "message" :
        "Circuit breaker reset successfuly",

        "circuit":
        "CLOSED"
    }

if __name__ == "__main__":
    uvicorn.run(
        "circuit_breaker:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )