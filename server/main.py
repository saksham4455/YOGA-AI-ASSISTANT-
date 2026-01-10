from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime
from contextlib import asynccontextmanager
import traceback

from services.rag_service import initialize_rag, query_rag
from services.safety_service import check_safety
from database import get_logs_collection

class ChatRequest(BaseModel):
    query: str

class FeedbackRequest(BaseModel):
    query: str
    feedback: str

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await initialize_rag()
    yield
    # Shutdown
    pass

app = FastAPI(lifespan=lifespan)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow all for dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return "Yoga AI API is running (Python/FastAPI). use POST /api/chat to interact."

@app.post("/api/chat")
async def chat(request: ChatRequest):
    query = request.query
    if not query:
        raise HTTPException(status_code=400, detail="Query is required")

    try:
        # 1. Safety Check
        safety_check = check_safety(query)
        if not safety_check["isSafe"]:
            # Log unsafe query (if DB available)
            try:
                logs_collection = await get_logs_collection()
                await logs_collection.insert_one({
                    "query": query,
                    "response": safety_check["message"],
                    "safety_flag": True,
                    "safety_reason": safety_check["reason"],
                    "timestamp": datetime.utcnow()
                })
            except Exception as db_error:
                print(f"DB logging failed (non-critical): {db_error}")
            
            return {
                "answer": safety_check["message"],
                "context": [],
                "isSafe": False
            }

        # 2. RAG Retrieval & Generation
        result = await query_rag(query)
        response_text = result["response"]
        context_docs = result["context"]
        context_strings = [d["pageContent"] for d in context_docs]

        # 3. Log Interaction (if DB available)
        try:
            logs_collection = await get_logs_collection()
            await logs_collection.insert_one({
                "query": query,
                "response": response_text,
                "retrieved_context": context_strings,
                "safety_flag": False,
                "timestamp": datetime.utcnow()
            })
        except Exception as db_error:
            print(f"DB logging failed (non-critical): {db_error}")

        return {
            "answer": response_text,
            "context": context_strings,
            "isSafe": True
        }

    except Exception as e:
        print(f"Chat API Error: {e}")
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")

@app.post("/api/feedback")
async def feedback(request: FeedbackRequest):
    """Handle user feedback on responses"""
    try:
        # Log feedback if DB is available
        logs_collection = await get_logs_collection()
        await logs_collection.insert_one({
            "query": request.query,
            "feedback": request.feedback,
            "timestamp": datetime.utcnow()
        })
        return {"status": "success", "message": "Feedback recorded"}
    except Exception as db_error:
        # If DB not available, just log it
        print(f"Feedback logging failed (non-critical): {db_error}")
        return {"status": "success", "message": "Feedback received (not persisted)"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=5000, reload=True)
