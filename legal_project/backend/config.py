import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.dirname(__file__))

UPLOAD_DIR = os.path.join(BASE_DIR, "data", "uploads")
VECTOR_DIR = os.path.join(BASE_DIR, "data", "vectordb")

# Models
LLM_MODEL = "mistral"
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# API Keys
# No API keys needed for local Ollama

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(VECTOR_DIR, exist_ok=True)
