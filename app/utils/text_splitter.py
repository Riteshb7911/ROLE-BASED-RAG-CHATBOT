# app/utils/text_splitter.py
"""
Text splitter for FinSolve RBAC RAG chatbot.

This module uses LangChain's RecursiveCharacterTextSplitter
to break large document texts into smaller overlapping chunks.

Each chunk will be embedded later for semantic search.
"""

from typing import List, Dict
from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_documents(
    documents: List[Dict],
    chunk_size: int = 1000,
    chunk_overlap: int = 100
) -> List[Dict]:
    """
    Split each document into text chunks for RAG processing.

    Args:
        documents: List of dicts (each with "text" and "source")
        chunk_size: max characters per chunk (default 1000)
        chunk_overlap: overlapping characters between chunks (default 100)

    Returns:
        List of dicts: [{"text": <chunk text>, "source": <file name>, "chunk_id": <int>}]
    """
    # Initialize LangChain's recursive text splitter
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", " ", ""]
    )

    chunks: List[Dict] = []

    # Iterate through all loaded documents
    for doc in documents:
        text = doc.get("text", "")
        source = doc.get("source", "unknown_source")

        if not text.strip():
            continue  # skip empty docs

        # Split the text into chunks
        split_texts = splitter.split_text(text)

        # Append each chunk with metadata
        for i, chunk in enumerate(split_texts):
            chunks.append({
                "text": chunk,
                "source": source,
                "chunk_id": i
            })

    return chunks
