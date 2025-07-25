from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI(
    title="FocusFlow API",
    description="Backend API for the FocusFlow Soul-Aligned Guidance System",
    version="0.1.0",
)

# CORS middleware configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with your frontend's URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check endpoint
@app.get("/")
async def root():
    return {"message": "Welcome to FocusFlow API", "status": "healthy"}

# Example endpoint
@app.get("/api/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello, {name}! Welcome to FocusFlow's cosmic guidance."}

# Agent response model
class AgentResponse(BaseModel):
    agent_name: str
    response: str
    confidence: float
    metadata: Optional[dict] = None

# Example agent endpoint
@app.post("/api/query", response_model=AgentResponse)
async def query_agent(query: str):
    # This is a placeholder for the actual agent orchestration logic
    return {
        "agent_name": "CosmicSynthesizer",
        "response": f"I've received your query: {query}. This is a placeholder response.",
        "confidence": 0.85,
        "metadata": {"status": "success", "model": "placeholder"}
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
