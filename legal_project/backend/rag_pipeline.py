from langchain_community.chat_models import ChatOllama
from backend.vectordb import get_collection
from backend.config import LLM_MODEL
from backend import embedder

# Initialize Ollama
llm = ChatOllama(model=LLM_MODEL, temperature=0.7)

def get_answer(query, chat_history=[]):
    collection = get_collection()
    
    # Generate embedding for the query
    query_embedding = embedder.embed_text([query])
    
    # Search with embedding
    results = collection.query(
        query_embeddings=query_embedding,
        n_results=5
    )
    
    if not results['documents'] or not results['documents'][0]:
        return "No relevant legal context found in the uploaded documents."

    context = "\n\n".join(results['documents'][0])
    
    # Format chat history
    history_text = "\n".join([f"{msg['role'].capitalize()}: {msg['content']}" for msg in chat_history[-5:]])
    
    prompt = f"""You are an expert legal analyst. Provide answers in a clear, structured, point-wise format.

       Instructions:
       1. Rely only on the information present in the provided context.
       2. If the answer cannot be derived from the context, state clearly: "Not found in the provided documents."
       3. Maintain legal accuracy and avoid assumptions.
       4. Provide the final output in structured bullet points or numbered points.
    
    Context:
    {context}
    
    Chat History:
    {history_text}
    
    Question: {query}
    
    Answer:"""
    
    response = llm.invoke(prompt)
    return response.content
