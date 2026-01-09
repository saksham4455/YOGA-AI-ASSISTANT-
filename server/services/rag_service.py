import os
import json
import re
from typing import List, Dict, Any
from dotenv import load_dotenv

load_dotenv()

DOC_STORE = [] # List of dicts: {pageContent, metadata}

def keyword_score(query: str, text: str) -> float:
    """Simple keyword matching score"""
    query_lower = query.lower()
    text_lower = text.lower()
    
    # Extract keywords from query (remove common words)
    common_words = {'what', 'is', 'the', 'a', 'an', 'how', 'do', 'i', 'can', 'should', 
                    'for', 'in', 'on', 'with', 'to', 'of', 'and', 'or', 'help', 'me'}
    keywords = [word for word in re.findall(r'\w+', query_lower) if word not in common_words]
    
    if not keywords:
        return 0.0
    
    # Count keyword matches
    score = 0.0
    for keyword in keywords:
        if keyword in text_lower:
            score += text_lower.count(keyword)
    
    # Normalize by length
    return score / len(text_lower) * 1000

def generate_response(query: str, top_docs: List[Dict[str, Any]]) -> str:
    """Generate a response based on retrieved documents"""
    if not top_docs:
        return ("I don't have specific information about that in my knowledge base. "
                "Please ask about yoga poses, their benefits, safety guidelines, or general yoga practice.")
    
    # Combine context from top documents
    response_parts = []
    
    for i, doc in enumerate(top_docs[:3]):
        content = doc["pageContent"]
        source = doc["metadata"].get("source", "Unknown")
        
        if i == 0:
            response_parts.append(f"Based on my knowledge base:\n\n{content}")
        else:
            response_parts.append(f"\n\nAdditionally: {content}")
    
    response = "".join(response_parts)
    
    # Add safety reminder if relevant
    query_lower = query.lower()
    if any(word in query_lower for word in ['safe', 'danger', 'injury', 'risk', 'contraindication']):
        response += ("\n\n⚠️ Remember: Always consult with a healthcare provider before starting "
                    "any new exercise program, especially if you have existing health conditions.")
    
    return response

async def initialize_rag():
    global DOC_STORE
    try:
        print("Loading Knowledge Base...")
        # Adjust path as needed. Assuming running from server/
        data_path = os.path.join(os.path.dirname(__file__), '../../data/yoga_knowledge_base.json')
        
        if not os.path.exists(data_path):
            print(f"Knowledge base file not found at: {data_path}")
            return

        with open(data_path, 'r', encoding='utf-8') as f:
            raw_data = json.load(f)

        docs = []
        for item in raw_data:
            text = ""
            source = ""
            if item.get('category') == 'Pose':
                text = (f"Pose: {item['name']}. Description: {item['description']}. "
                        f"Benefits: {', '.join(item['benefits'])}. "
                        f"Safety: {item.get('safety_guidelines', '')}. "
                        f"Contraindications: {', '.join(item.get('contraindications', [])) if item.get('contraindications') else 'None'}.")
                source = item['name']
            else:
                text = f"Topic: {item.get('topic')}. Safety Info: {item.get('content')}"
                source = item.get('topic')
            
            docs.append({"pageContent": text, "metadata": {"source": source}})

        # Store documents without embeddings
        DOC_STORE.extend(docs)
            
        print(f"RAG Initialized: {len(DOC_STORE)} documents loaded.")
        
    except Exception as e:
        print(f"RAG Initialization Failed: {e}")

async def query_rag(question: str) -> Dict[str, Any]:
    if not DOC_STORE:
        return {
            "response": "System is initializing or offline.",
            "context": []
        }

    try:
        # Score documents using keyword matching
        scored_docs = []
        for doc in DOC_STORE:
            score = keyword_score(question, doc["pageContent"])
            scored_docs.append({**doc, "score": score})
        
        # Sort and take top 3
        scored_docs.sort(key=lambda x: x["score"], reverse=True)
        top_docs = scored_docs[:3]

        # Generate response from retrieved documents
        response_text = generate_response(question, top_docs)
        
        return {
            "response": response_text,
            "context": top_docs
        }

    except Exception as e:
        print(f"RAG Query Error: {e}")
        raise e
