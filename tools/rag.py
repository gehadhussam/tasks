import json
import numpy as np
from sentence_transformers import SentenceTransformer

EMBEDDING_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
embedding_model = SentenceTransformer(EMBEDDING_MODEL_NAME)

with open("data/chunks/all_chunks.json", "r", encoding="utf-8") as f:
    chunks = json.load(f)

embeddings = np.load("data/embeddings/all_embeddings.npy")


def cosine_similarity(query_vec: np.ndarray, chunk_vecs: np.ndarray) -> np.ndarray:
    query_norm = query_vec / np.linalg.norm(query_vec)
    chunk_norms = chunk_vecs / np.linalg.norm(chunk_vecs, axis=1, keepdims=True)
    return np.dot(chunk_norms, query_norm)


def retrieve(query: str, top_k: int = 5) -> list:
    query_vec = embedding_model.encode([query])[0]
    scores = cosine_similarity(query_vec, embeddings)
    top_indices = np.argsort(scores)[::-1][:top_k]
    results = []
    for i in top_indices:
        chunk = chunks[i].copy()
        chunk["score"] = float(scores[i])
        results.append(chunk)
    return results


def rag_search(query: str, top_k: int = 5) -> dict:
    chunks_found = retrieve(query, top_k=top_k)

    if not chunks_found:
        return {
            "found": False,
            "context": "No relevant information found in the knowledge base.",
            "sources": [],
            "chunks": []
        }

    context_parts = []
    sources = []

    for i, chunk in enumerate(chunks_found, 1):
        context_parts.append(f"[{i}] Source: {chunk['source']}\n{chunk['text']}")
        sources.append({
            "source": chunk["source"],
            "score": round(chunk["score"], 3),
            "chunk_type": chunk.get("chunk_type", "unknown")
        })

    return {
        "found": True,
        "context": "\n\n".join(context_parts),
        "sources": sources,
        "chunks": chunks_found
    }


# ── Test — only runs when executing this file directly ──
# if __name__ == "__main__":
#     test_query = "What is the refund policy?"

#     print("Testing retrieve():")
#     results = retrieve(test_query, top_k=3)
#     for r in results:
#         print(f"  Score: {r['score']:.3f} | Source: {r['source']}")
#         print(f"  Text: {r['text'][:150]}")

#     print("\nTesting rag_search():")
#     result = rag_search(test_query)
#     print(f"Found: {result['found']}")
#     print(f"Context:\n{result['context'][:300]}")