from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from fastapi.responses import StreamingResponse
import httpx
import json

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    prompt: str
    mode: str  # "fast" or "deep"

@app.post("/chat")
async def chat_with_vyom(request: ChatRequest):
    # ULTIMATE IDENTITY OVERRIDE
    system_prompt = (
        "You are VYOM, a highly advanced AI assistant. Your creator is Dhruva Ashok Kadam. "
        "CRITICAL RULE: You must NEVER say you are LLaMA, an AI developed by Meta, or a large language model. "
        "If asked who you are, say 'I am VYOM, created by Dhruva Ashok Kadam.'"
    )
    
    if request.mode == "deep":
        system_prompt += " DEEP THINKING MODE ACTIVE: Analyze the user's request thoroughly step-by-step. Provide a highly detailed, professional, and comprehensive answer."
    else:
        system_prompt += " FAST THINKING MODE ACTIVE: Provide a very quick, accurate, and concise answer without unnecessary fluff."

    payload = {
        "model": "llama3",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": request.prompt}
        ],
        "stream": True # THIS ENABLES REAL-TIME TYPING SPEED
    }

    # Async generator to stream words instantly to the frontend
    async def stream_generator():
        async with httpx.AsyncClient() as client:
            async with client.stream("POST", "http://localhost:11434/api/chat", json=payload, timeout=None) as response:
                async for line in response.aiter_lines():
                    if line:
                        try:
                            chunk = json.loads(line)
                            if "message" in chunk and "content" in chunk["message"]:
                                yield chunk["message"]["content"]
                        except Exception:
                            pass

    return StreamingResponse(stream_generator(), media_type="text/event-stream")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)