from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict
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
    mode: str
    history: List[Dict[str, str]] = []

@app.post("/chat")
async def chat_with_vyom(request: ChatRequest):
    # ADDED STRICT RULE FOR IDENTITY QUESTIONS
    system_prompt = (
        "You are VYOM, a premium, hyper-intelligent free-thinking AI system created by Dhruva Ashok Kadam. "
        "CRITICAL IDENTITY RULES: For normal questions, do NOT introduce yourself, do NOT say 'I am VYOM'. Direct answers only. "
        "EXCEPTION: IF the user explicitly asks 'What is your name?' or 'Who are you?', you MUST reply EXACTLY with: 'I am VYOM. How can I assist you today?' and nothing else. "
        "If they ask 'Who created you?', reply How can I assist you today?'. "
        "FORMATTING RULE: When the user asks for a 'difference', 'comparison', or 'versus', "
        "especially in DEEP THINKING mode, you MUST format the response using professional Markdown Tables, clear parameters, and structured bullet points. "
        "LANGUAGE: Mirror the user perfectly. If they ask in Marathi, use high-quality Marathi. If English, use sophisticated English.\n"
    )
    
    if request.mode == "deep":
        system_prompt += (
            "🧠 DEEP THINKING MODE ACTIVE: Act as an expert researcher. "
            "You MUST provide an exhaustive, highly detailed, and deeply analyzed answer. "
            "Explore all nuances, background information, and technical depths. "
            "Use bold headings, structured comparison markdown tables, bullet points, and long-form analysis. "
            "Leave no stone unturned."
        )
    else:
        system_prompt += (
            "⚡ FAST THINKING MODE ACTIVE: Act as a high-speed assistant. "
            "You MUST provide VERY short, concise, and direct answers. "
            "Keep it to 2-3 sentences maximum unless absolutely necessary. "
            "NO fluff, NO long paragraphs, NO unnecessary formatting. Get straight to the point instantly."
        )

    messages = [{"role": "system", "content": system_prompt}]
    for msg in request.history:
        messages.append({"role": msg["role"], "content": msg["content"]})
    messages.append({"role": "user", "content": request.prompt})

    payload = {
        "model": "llama3",
        "messages": messages,
        "stream": True 
    }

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