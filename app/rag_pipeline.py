# app/rag_pipeline.py
"""
RAG pipeline:
- Load documents allowed for the user's role (or from provided dirs/files)
- Split documents into chunks
- Embed chunks and build a FAISS index
- Embed the query and retrieve top-K similar chunks
- Call the LLM client to generate a final answer using retrieved context
- Return answer and source list
"""

from typing import Dict, Any, List, Optional
import numpy as np

# Role access mapping
from app.role_manager import ROLE_ACCESS

# Utilities to load and split documents
from app.utils.document_loader import load_documents
from app.utils.text_splitter import split_documents

# Embedding and vector-search helpers
from app.utils.embeddings import (
    get_embedding_model,
    embed_texts,
    build_faiss_index,
    similarity_search
)

# LLM client (mock or real; returns text answer from context)
from app.llm_client import generate_answer


def process_query(
    role: str,
    query: str,
    top_k: int = 3,
    allowed_dirs: Optional[List[str]] = None,
    allowed_file_paths: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
    Main RAG orchestration function.

    Inputs:
      - role: user's role (controls which folders to load) -- used only if allowed_dirs/allowed_file_paths not provided
      - query: user question
      - top_k: number of top context chunks to retrieve
      - allowed_dirs: optional list of folder paths (strings) to load documents from (overrides role-based folders)
      - allowed_file_paths: optional list of explicit file paths (strings) to load documents from (highest precedence)

    Returns:
      {"answer": str, "sources": List[str], "confidence": Optional[float]}
    """

    # 1) Determine allowed folders or files
    # Priority: allowed_file_paths > allowed_dirs > role-based mapping
    if allowed_file_paths:
        # load_documents should be able to accept a list of file paths
        documents = load_documents(allowed_file_paths)
    else:
        if allowed_dirs:
            # allowed_dirs may be folder names or absolute folder paths
            documents = load_documents(allowed_dirs)
        else:
            # fallback to role-based mapping (ROLE_ACCESS contains folder names like "hr", "finance", ...)
            allowed_folders = ROLE_ACCESS.get(role, ["general"])
            documents = load_documents(allowed_folders)

    # 2) Validate loaded documents
    if not documents:
        return {"answer": "No documents available for your role / selection.", "sources": [], "confidence": 0.0}

    # 3) Split documents into overlapping chunks suitable for embeddings
    #    split_documents returns list of {"text": ..., "source": ..., "chunk_id": ...}
    chunks = split_documents(documents, chunk_size=1000, chunk_overlap=100)

    # 4) Prepare texts and metadata arrays
    texts = [c["text"] for c in chunks]
    metadatas = [{"source": c["source"], "chunk_id": c["chunk_id"]} for c in chunks]

    # 5) Compute embeddings for all chunks (numpy array shape: (n_chunks, dim))
    if len(texts) == 0:
        return {"answer": "No text chunks to search.", "sources": [], "confidence": 0.0}

    try:
        embeddings = embed_texts(texts)  # returns normalized float32 numpy array
    except Exception:
        return {"answer": "Error processing documents. Please try again.", "sources": [], "confidence": 0.0}

    # 6) Build FAISS index from embeddings (inner-product on normalized vectors -> cosine)
    index = build_faiss_index(embeddings)

    # 7) Embed the query using the same model (and normalize)
    model = get_embedding_model()  # SentenceTransformer or similar model instance
    q_emb = model.encode([query], convert_to_numpy=True)
    q_emb = q_emb / (np.linalg.norm(q_emb, axis=1, keepdims=True) + 1e-10)
    q_emb = q_emb.astype("float32")

    # 8) Search top_k similar chunks
    scores, indices = similarity_search(index, embeddings, q_emb, top_k=top_k)

    # 9) Collect retrieved contexts and source file names (deduplicated, ordered)
    contexts: List[str] = []
    sources: List[str] = []
    for idx in indices:
        if idx < 0 or idx >= len(texts):
            continue
        contexts.append(texts[int(idx)])
        src = metadatas[int(idx)]["source"]
        if src not in sources:
            sources.append(src)

    # 10) If no contexts found, return a friendly message
    if not contexts:
        return {"answer": "I couldn't find any relevant information in the available documents.", "sources": [], "confidence": 0.0}

    # 11) Generate final answer using LLM client (provide query + contexts)
    answer = generate_answer(query=query, contexts=contexts)

    # 12) Return the answer and the list of source documents
    return {"answer": answer, "sources": sources, "confidence": None}
