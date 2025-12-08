import chromadb
from backend.config import VECTOR_DIR

# Use PersistentClient for data persistence
client = chromadb.PersistentClient(path=VECTOR_DIR)

def get_collection():
    return client.get_or_create_collection("legal_clauses")

import uuid

def add_documents(chunks, embeddings, metadata):
    col = get_collection()
    # Generate unique IDs for each chunk
    ids = [str(uuid.uuid4()) for _ in range(len(chunks))]
    
    col.add(
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadata,
        ids=ids
    )

def search(query, embedding, top_k=5):
    col = get_collection()
    return col.query(query_embeddings=[embedding], n_results=top_k)
