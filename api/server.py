import os
import sys
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
from loguru import logger

# Add parent to path to import core modules
sys.path.append(str(Path(__file__).resolve().parent.parent))
from app import App

app = FastAPI(title="KINETIC-BRAIN OS API", version="1.0.0")

# Setup CORS for Frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine_app = App()

class IntentRequest(BaseModel):
    intent: str

@app.post("/api/chat")
async def handle_chat(req: IntentRequest):
    logger.info(f"[API] Received Intent: {req.intent}")
    try:
        # Since engine is currently synchronous, this will block the request until completion.
        # Future architecture should stream this.
        report = engine_app.start_workflow(req.intent)
        return {"success": True, "report": report}
    except Exception as e:
        logger.error(f"[API] Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/health")
async def health_check():
    return {"status": "ok", "system": "KINETIC-BRAIN"}

if __name__ == "__main__":
    logger.info("Starting KINETIC-BRAIN API Server on port 8000...")
    uvicorn.run(app, host="0.0.0.0", port=8000)
