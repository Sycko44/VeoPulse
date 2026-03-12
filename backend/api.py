from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import sys, os

# Résolution des imports relatifs
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.nexus_core import NexusCore
from core.veo_engine import analyze, AXES

app = FastAPI(title="VeoPulse NexusCore", version="2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

nexus = NexusCore()

class Message(BaseModel):
    text: str
    history: Optional[List[dict]] = []

class HealthResponse(BaseModel):
    system: str
    version: str
    axes: List[str]
    ollama: str

@app.get("/", response_model=dict)
def root():
    return {"system": "VeoPulse Core", "status": "active"}

@app.get("/health")
async def health():
    import httpx
    ollama_ok = "offline"
    try:
        async with httpx.AsyncClient(timeout=3) as c:
            r = await c.get("http://localhost:11434/api/tags")
            if r.status_code == 200:
                models = [m["name"] for m in r.json().get("models", [])]
                ollama_ok = f"online ({', '.join(models)})"
    except Exception:
        pass
    return {"system": "VeoPulse NexusCore", "version": "2.0", "axes": AXES, "ollama": ollama_ok}

@app.post("/veo/analyze")
async def veo_analyze(msg: Message):
    result = await analyze(msg.text, msg.history)
    return result
