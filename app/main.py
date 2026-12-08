"""HTTP entry point. Run with: uvicorn app.main:app --reload"""

from fastapi import FastAPI
from pydantic import BaseModel, Field

from .conversation import reply
from .database import seed_demo
from .library import LibraryError, list_inventory


app = FastAPI(title="Community Library Equipment Assistant")


class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=100)
    message: str = Field(min_length=1, max_length=1000)


@app.on_event("startup")
def start_database():
    seed_demo()


@app.post("/chat")
def chat(request: ChatRequest):
    return {"reply": reply(request.session_id, request.message)}


@app.get("/inventory")
def inventory(start: str | None = None, end: str | None = None):
    try:
        return list_inventory(start=start, end=end)
    except LibraryError as error:
        return {"error": str(error)}
