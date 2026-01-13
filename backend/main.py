import os
import sys

# Monkeypatch to fix CodeCarbonCallback error in transformers/sentence-transformers
try:
    import transformers.integrations
    if not hasattr(transformers.integrations, "CodeCarbonCallback"):
        transformers.integrations.CodeCarbonCallback = type("CodeCarbonCallback", (), {})
except (ImportError, AttributeError):
    pass

from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from dotenv import load_dotenv
import database

# Use absolute path for secrets.env
base_dir = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(base_dir, "secrets.env"))

import chat_service

app = FastAPI(title="RAG Chatbot API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

chat_service_instance = chat_service.ChatService()

class ChatRequest(BaseModel):
    message: str
    selected_text: Optional[str] = None
    history: List[Dict[str, str]] = []

@app.on_event("startup")
async def startup_event():
    await database.init_db()

@app.get("/")
async def root():
    return {"status": "ok", "service": "RAG Chatbot (Gemini + Neon)"}

@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    try:
        response = await chat_service_instance.process_user_message(
            message=request.message,
            selected_text=request.selected_text,
            history=request.history
        )
        return {"response": response}
    except Exception as e:
        print(f"Error processing chat: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
