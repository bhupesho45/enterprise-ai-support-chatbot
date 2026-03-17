# Minimal RAG implementation - no external dependencies

import pickle
import os
from dotenv import load_dotenv
import requests
import json

# Load environment variables
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

def answer_policy_question_minimal(question):
    """Minimal RAG implementation with basic similarity"""
    
    # Load vector store
    try:
        with open("rag/vector_db/vector_store.pkl", 'rb') as f:
            vector_store = pickle.load(f)
    except FileNotFoundError:
        return "Sorry, policy database is not available. Please contact support."

    # Simple keyword-based search for now
    question_lower = question.lower()
    policy_text = vector_store['texts'][0] if vector_store['texts'] else ""
    
    # Check if question contains keywords from policy
    if any(keyword in question_lower for keyword in ["leave", "policy", "holiday", "maternity", "sick", "annual"]):
        return f"""Based on company policies:

{policy_text}

For more specific information, please contact HR."""
    
    # If no API key, provide basic response
    if not GROQ_API_KEY or GROQ_API_KEY == "your_groq_api_key_here":
        return "Please configure your Groq API key in .env file to enable AI responses."
    
    # Try to use Groq API for other questions
    try:
        client = Groq(api_key=GROQ_API_KEY)
        
        prompt = f"""Answer this employee question about company policy:

Question: {question}

Provide a helpful response based on common company policies."""
        
        response = client.chat.completions.create(
            model="llama3-8b-8192",
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content
    except:
        return "I apologize, but I'm having trouble connecting to the AI service. Please contact HR for policy questions."
