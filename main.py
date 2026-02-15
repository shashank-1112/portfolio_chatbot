# main.py

from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from resume_bot import ask_resume_bot

app = FastAPI(title="Shashank Resume AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # dev only
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str


@app.get("/")
def home():
    return {"message": "Resume AI running 🚀"}


@app.post("/chat")
def chat(req: ChatRequest):
    answer = ask_resume_bot(req.message)
    return {
        "response": answer,
        "format": "markdown"
    }
