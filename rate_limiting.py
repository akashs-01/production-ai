import time
from fastapi import FastAPI, HTTPException
import uvicorn

app = FastAPI()

# store request timestamps
# e.g
# {
#    "user1": [100.2, 105.6, 110.4]
# }

request_history = {}

def check_rate_limit(
        user_id: str,
        limit: int = 5,
        window: int = 60
):
    current_time = time.time()
    # new user
    if user_id not in request_history:
        request_history[user_id] = []

    # remove requests older than current window
    request_history[user_id] = [
        timestamp
        for timestamp in request_history[user_id]
        if current_time - timestamp < window
    ]

    # count recent requests
    request_count = len(
        request_history[user_id]
    )

    # too many requests?
    if request_count >= limit:
        return False

    # record current request
    request_history[user_id].append(
        current_time
    )
    return True

@app.get("/limited")
async def limited_endpoint(
    user_id:str
):
    # check whether user allowed
    allowed = check_rate_limit(user_id)

    # reject excessive traffic
    if not allowed:
        raise HTTPException(
            status_code=429,
            detail="Too many requests"
        )

    return {
        "message" :
        "Your request was accepted"
    }

if __name__ == "__main__":
    uvicorn.run(
        "rate_limiting:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )