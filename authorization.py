from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import APIKeyHeader
import uvicorn

app = FastAPI()

API_KEY = "free-345"

api_key_header = APIKeyHeader(
    name="X-API-Key"
)

# database
# free-345
# premium-456
# admin-567

users = {
    "free-345": "free",
    "premium-456": "premium",
    "admin-567": "admin"
}

def get_user_role(
        api_key: str = Depends(api_key_header)
):
    role = users.get(api_key)

    if role is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid API Key"
        )

    return role

@app.post("/premium-chat")
async def premium_chat(
    message: str,
    role: str = Depends(get_user_role)
):
    if role not in ["premium", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="Access denied. Premium or admin role required."
        )

    return {
        "answer":
        f"Premium AI answered: {message}"
    }

if __name__ == "__main__":
    uvicorn.run(
        "authorization:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )