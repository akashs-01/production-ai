import uvicorn

from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI()

class ChatRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=2000
    )

    temperature: float = Field(
        default=0.7,
        ge=0,
        le=2
    )

class ChatResponse(BaseModel):
    answer: str
    model: str

@app.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest
):
    print(request.message)
    print(request.temperature)

    answer = (
        f"You asked: {request.message}"
    )

    return ChatResponse(
        answer=answer,
        model="demo-model"
    )

if __name__ == "__main__":
    uvicorn.run(
        "pydanticlearn:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )