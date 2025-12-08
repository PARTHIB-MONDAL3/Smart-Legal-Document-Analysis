from sentence_transformers import SentenceTransformer
import torch

# Check if GPU is available
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Using device: {device}")

model = SentenceTransformer("all-MiniLM-L6-v2", device=device)

def embed_text(chunks):
    # Increase batch_size for speed
    return model.encode(chunks, batch_size=32, show_progress_bar=True)