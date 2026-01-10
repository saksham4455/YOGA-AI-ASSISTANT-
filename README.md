 Wellness Next You - Yoga AI Assistant

# Project Overview

" Wellness Next You " is an intelligent, full-stack AI system designed to assist users with yoga and wellness queries. It combines a modern, responsive React frontend with a robust FastAPI backend to provide safe, context-aware answers.
The core of the system is a "Retrieval-Augmented Generation (RAG)" pipeline that retrieves trusted yoga knowledge from a structured database and ensures user safety by filtering out critical medical emergency queries.



# Architecture

1. User Interaction: Users interact with the sleek React + Vite frontend.
2. API Request: The client sends a "POST" request to the FastAPI backend (/api/chat).
3. Safety Check: The backend first validates the query using the Safety Service to screen for medical emergencies.
4. Knowledge Retrieval: If safe, the RAG Service queries the local JSON Knowledge Base to find relevant yoga information.
5. Response Generation: The system constructs a helpful response based on the retrieved context.
6. Logging: All interactions (queries, responses, and safety flags) are logged to MongoDB for future analysis.


# Key Components:
1.  Frontend: Built with React 19 and Vite, styled with TailwindCSS . It handles user input and displays chat history with a premium UI.
2.  Backend: Powered by FastAPI (Python). It serves as the orchestration layer for safety checks and knowledge retrieval.
3.  Database: MongoDB is used for logging user interactions and feedback for future analysis and fine-tuning.
4.  Knowledge Base: A curated local JSON dataset (data/yoga_knowledge_base.json) acting as the source of truth.



#  Setup Steps

=> Prerequisites
- Node.js (v18+)
- Python (v3.10+)
- MongoDB (Local instance running on localhost:27017)

1. Database Setup
Ensure your local MongoDB instance is running. The application will automatically create a database named yoga_app and a collection logs upon the first write operation.

### 2. Environment Variables
No manual (.env ) file creation is strictly necessary if running defaults, but the backend is configured to look for one.
Location: ./server/.env
env:
PORT=5000
MONGO_URI=mongodb://localhost:27017/yoga_app


# How to Run Locally

# Backend (Server)
1.  Navigate to the server directory:
        cd server
    
2.  Install Python dependencies (create a virtual environment if preferred):
        pip install fastapi uvicorn motor python-dotenv
    
3.  Start the FastAPI server:
        python main.py
    
    *The server runs on `http://localhost:5000`*

# Frontend (Client)
1.  Open a new terminal and navigate to the client directory:
        cd client
    
2.  Install dependencies:
        npm install
    
3.  Start the development server:
        npm run dev
    
    Typically runs on `http://localhost:5173`


# Services & Logic

 1. RAG Pipeline (Retrieval-Augmented Generation)
Implementation: `server/services/rag_service.py`

Why this choice?
Instead of a heavy vector database (like Pinecone or Chroma) requiring embeddings and GPU resources, this MVP uses a Keyword-Weighted Retrieval System.
-   Efficiency: Loads the entire JSON knowledge base into memory (~16KB is negligible).
-   Determinism: Uses a scoring algorithm that boosts matches based on unique keyword frequency (TF-IDF style logic) rather than semantic approximation. This ensures that exact matches for pose names (e.g., "Downward Dog") consistently return the correct data.
-   Context Construction: Top 3 matching documents are concatenated to form the context passed to the response generator.

 2. Safety Logic
Implementation: `server/services/safety_service.py`
Health-related AI requires strict guardrails.
-   Pre-computation: Before any RAG or LLM processing, the query is screened against a `DANGEROUS_KEYWORDS` list (e.g., "heart attack", "broken bone").
-   Immediate Block: If a match is found, the system **short-circuits** and returns a pre-scanned medical disclaimer. This prevents the AI from Hallucinating medical advice for emergencies.



# Data Models

# REST API Models
ChatRequest (`POST /api/chat`)
```json
{
  "query": "string (required)"
}
```

FeedbackRequest (`POST /api/feedback`)
```json
{
  "query": "string",
  "feedback": "string"
}
```

# Database Schema (MongoDB)

Collection:`logs`
Each interaction is logged for auditing:

```json
{
  "_id": "ObjectId(...)",
  "query": "User's original question",
  "response": "System generated answer",
  "retrieved_context": [
    "Context string 1 from knowledge base",
    "Context string 2..."
  ],
  "safety_flag": false, 
  "timestamp": "2024-01-01T12:00:00.000Z"
}
```
If a safety violation occurs:
```json
{
  "query": "Help I have chest pain",
  "response": "I am an AI, not a doctor...",
  "safety_flag": true,
  "safety_reason": "Medical Emergency Detected",
  "timestamp": "..."
}
```


Demo Video URL : https://youtu.be/vq8TLo45_O8
