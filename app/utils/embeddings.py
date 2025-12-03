# app/utils/embeddings.py
"""
Embeddings and FAISS helper for FinSolve RAG chatbot.

Responsibilities:
 - Load the SentenceTransformer embedding model
 - Convert text chunks into dense embeddings
 - Build an in-memory FAISS index
 - Perform similarity search (cosine similarity via inner product)
"""

from typing import List, Tuple
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer


# 1️⃣ Cache model globally to avoid reloading for every query
_model = None


def get_embedding_model() -> SentenceTransformer:
    """
    Load (or reuse) the SentenceTransformer embedding model.

    Returns:
        SentenceTransformer instance
    """
    global _model
    if _model is None:
        # lightweight, fast, high-quality embeddings for semantic search
        _model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    return _model


def embed_texts(texts: List[str]) -> np.ndarray:
    """
    Convert a list of texts into normalized embeddings.

    Args:
        texts: list of strings

    Returns:
        np.ndarray of shape (n_texts, dim) with dtype float32
    """
    model = get_embedding_model()
    embeddings = model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
    # Normalize each embedding to unit length (for cosine similarity)
    embeddings = embeddings / (np.linalg.norm(embeddings, axis=1, keepdims=True) + 1e-10)
    return embeddings.astype("float32")


def build_faiss_index(embeddings: np.ndarray) -> faiss.Index:
    """
    Build an in-memory FAISS index for cosine similarity search.

    Args:
        embeddings: numpy array (n_vectors, dim)

    Returns:
        faiss.IndexFlatIP (inner product index)
    """
    dim = embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)  # Inner product = cosine for normalized vectors
    index.add(embeddings)
    return index


def similarity_search(
    index: faiss.Index,
    embeddings: np.ndarray,
    query_emb: np.ndarray,
    top_k: int = 3
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Search the FAISS index for top-k similar chunks to a query.

    Args:
        index: FAISS index built from chunk embeddings
        embeddings: original embedding matrix (for optional debugging)
        query_emb: embedding for the query (shape (1, dim))
        top_k: number of results to retrieve

    Returns:
        Tuple of (scores, indices)
    """
    # search returns distances (inner product scores) and indices
    scores, indices = index.search(query_emb, top_k)

    # Flatten outputs for easier iteration
    return scores.flatten(), indices.flatten()
