# rag/rag_pipeline.py

"""
RAG pipeline:
Search relevant policy information
and generate answer using LLM
"""

import pickle
import numpy as np
import os
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from groq import Groq

# Load environment variables
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

class SimpleEmbeddings:
    def __init__(self, model_name="sentence-transformers/all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)
    
    def embed_documents(self, texts):
        return self.model.encode(texts)
    
    def embed_query(self, text):
        return self.model.encode([text])[0]


def answer_policy_question(question):

    # Load vector store
    try:
        with open("rag/vector_db/vector_store.pkl", 'rb') as f:
            vector_store = pickle.load(f)
    except FileNotFoundError:
        return "Sorry, the policy database is not available. Please contact support."

    embeddings = SimpleEmbeddings()
    
    # Search for relevant documents
    query_embedding = embeddings.embed_query(question)
    
    # Calculate similarity scores
    similarities = []
    for doc_embedding in vector_store['embeddings']:
        similarity = np.dot(query_embedding, doc_embedding) / (
            np.linalg.norm(query_embedding) * np.linalg.norm(doc_embedding)
        )
        similarities.append(similarity)
    
    # Get top 3 most similar documents
    top_indices = np.argsort(similarities)[-3:][::-1]
    context_docs = [vector_store['texts'][i] for i in top_indices]
    
    # Combine retrieved text
    context = "\n".join(context_docs)

    # Connect to Groq LLM
    if not GROQ_API_KEY or GROQ_API_KEY == "your_groq_api_key_here":
        return "Please configure your Groq API key in the .env file to enable AI responses."
    
    client = Groq(api_key=GROQ_API_KEY)

    prompt = f"""
Answer the employee question using the company policy.

Context:
{context}

Question:
{question}
"""

    try:
        response = client.chat.completions.create(
            model="llama3-8b-8192",
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content
    except Exception as e:
        # Fallback to context-based answer if LLM fails
        if context.strip():
            return f"Based on company policies:\n\n{context[:500]}...\n\nFor more specific information, please contact HR."
        else:
            return "I apologize, but I cannot find relevant policy information. Please contact HR for assistance."