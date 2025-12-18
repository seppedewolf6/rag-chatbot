# app/main.py
from fastapi import FastAPI
from app.api.chat_controller import router as chat_router

app = FastAPI(title="Boardgame AI Chatbot")

app.include_router(chat_router)

@app.get("/")
def read_root():
    return {"message": "AI Chatbot Service is online!"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}
