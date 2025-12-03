# app/schemas/chat_schema.py
"""
Schema definitions for FinSolve RBAC Chatbot.

This module defines data validation models using Pydantic
for both incoming chat requests and outgoing responses.
"""

from pydantic import BaseModel
from typing import List, Optional


class ChatRequest(BaseModel):
    """
    Model for incoming chat queries from Streamlit UI.
    Example:
        {
            "message": "Show me the latest marketing expenses report."
        }
    """
    message: str


class ChatResponse(BaseModel):
    """
    Model for chatbot responses returned by FastAPI.
    Example:
        {
            "username": "Bruce",
            "role": "marketing",
            "query": "Show me the latest marketing expenses report.",
            "answer": "The latest report indicates total spending of $120k...",
            "sources": ["marketing/expenses_2023.md"]
        }
    """
    username: str
    role: str
    query: str
    answer: str
    sources: Optional[List[str]] = []
