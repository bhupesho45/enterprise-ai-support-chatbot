# rag/embed_documents.py

"""
Create vector embeddings for company policies
"""

from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import CharacterTextSplitter
from langchain_community.vectorstores import FAISS
from sentence_transformers import SentenceTransformer
import numpy as np
import pickle
import os


class SimpleEmbeddings:
    def __init__(self, model_name="sentence-transformers/all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)
    
    def embed_documents(self, texts):
        return self.model.encode(texts)
    
    def embed_query(self, text):
        return self.model.encode([text])[0]


def create_vector_store():

    loader = TextLoader("data/policies/company_policies.txt")

    documents = loader.load()

    splitter = CharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    docs = splitter.split_documents(documents)

    # Use simple embeddings wrapper
    embeddings = SimpleEmbeddings()

    # Create texts list
    texts = [doc.page_content for doc in docs]
    
    # Create embeddings
    text_embeddings = embeddings.embed_documents(texts)
    
    # Create simple vector store
    vector_store = {
        'texts': texts,
        'embeddings': text_embeddings
    }
    
    # Save vector store
    os.makedirs("rag/vector_db", exist_ok=True)
    with open("rag/vector_db/vector_store.pkl", 'wb') as f:
        pickle.dump(vector_store, f)

    print("Vector database created successfully!")


if __name__ == "__main__":
    create_vector_store()