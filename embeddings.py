import json
import numpy as np
from sentence_transformers import SentenceTransformer
import os

os.makedirs("data/embeddings", exist_ok=True)

EMBEDDING_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
embedding_model = SentenceTransformer(EMBEDDING_MODEL_NAME)

with open("data/chunks/all_chunks.json", "r", encoding="utf-8") as f:
    chunks = json.load(f)

texts = [chunk["text"] for chunk in chunks]
embeddings = embedding_model.encode(texts, show_progress_bar=True)
np.save("data/embeddings/all_embeddings.npy", embeddings)

print(f"Done — {len(chunks)} chunks embedded and saved.")
print(f"Embedding shape: {embeddings.shape}")