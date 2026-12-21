import time
from fastapi import HTTPException
from src.config import settings

# e.g
# {
#    "course-secret": [timestamp1, timestamp2]
# }

request_history: dict[str, list[float]] = {}

def check_rate_limit(client_id: str):
    """
    Allow limited in window

    Prod. uses Redis or API gateway
    """

    now = time.time()

    if client_id not in request_history:
        request_history[client_id] = []

    request_history[client_id] = [
        timestamp 
        for timestamp in request_history[client_id]
        if now - timestamp < settings.rate_window_seconds
    ]

    if len(request_history[client_id]) >= settings.rate_limit:
        raise HTTPException(
            status_code=429,
            detail="Too many requests. Please try again later."
        )

    request_history[client_id].append(now)