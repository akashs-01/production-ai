from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import APIKeyHeader
import uvicorn

app = FastAPI()

API_KEY = "Akash345"

api_key_header = APIKeyHeader(
    name="X-API-Key"
)

def verify_api_key(
        api_key: str = Depends(api_key_header)
):
    if api_key != API_KEY:
        raise HTTPException(
            status_coded=401,
            detail="Invalid API Key"
        )

    return api_key

@app.post("/secure-chat")
async def secure_chat(
    message: str,

    api_key: str = Depends(verify_api_key)
):
    return {
        "answer":
        f"Secure AI response for: {message}"
    }

if __name__ == "__main__":
    uvicorn.run(
        "authenication:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )