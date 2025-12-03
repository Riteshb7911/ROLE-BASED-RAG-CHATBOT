# app/llm_client.py
"""
LLM client for FinSolve RBAC RAG Chatbot.

Behavior:
- If Groq is available (package installed) and environment variable GROQ_API_KEY
  is set, the module will call Groq to generate an answer.
- Otherwise it falls back to a safe local mock summarizer so you can test offline.

Public API:
- generate_answer(query: str, contexts: List[str]) -> str
"""
from dotenv import load_dotenv
from groq import Groq
from typing import List, Optional
import os

load_dotenv()


def _mock_answer_from_contexts(query: str, contexts: List[str]) -> str:
    """
    Simulate an answer by summarizing the retrieved contexts and lightly referencing the user’s query.

    This avoids dependency on external APIs during development.
    """
    # Combine a few top contexts
    combined_context = "\n\n---\n\n".join(contexts[:3]) if contexts else "(no context available)"

    # Truncate if too long
    if len(combined_context) > 1500:
        combined_context = combined_context[:1500] + "... (truncated)"

    answer = (
        f"Mock response (no external LLM used).\n\n"
        f"Question: {query}\n\n"
        f"Summary of top contexts:\n\n{combined_context}\n\n"
        f"(When you set GROQ_API_KEY and install the `groq` package, "
        f"this function can call the Groq API for real LLM responses.)"
    )
    return answer

def _call_groq(query: str, contexts: List[str], model: str = "llama-3.3-70b-versatile") -> Optional[str]:
    """
    Call Groq (if available). Returns the generated text or None on failure.
    """
    if Groq is None:
        return None

    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return None

    try:
        client = Groq(api_key=api_key)
        # Build a simple chat-style prompt: you can customize this later
        context_text = "\n\n".join(contexts[:5]) if contexts else ""
        prompt = (
 
    f"You are an expert corporate assistant analyzing company documents. "
    f"Use the provided context to give a comprehensive, accurate answer.\n\n"
    
    f"CONTEXT:\n{context_text}\n\n"
    
    f"USER QUESTION: {query}\n\n"
    
    f"ANSWER REQUIREMENTS:\n"
    f"1. Provide detailed, specific information from the context\n"
    f"2. Include relevant numbers, dates, names, and key facts\n"
    f"3. Structure the answer logically with clear explanations\n"
    f"4. If the context contains multiple relevant points, cover them all\n"
    f"5. Use bullet points or numbered lists for clarity when appropriate\n"
    f"6. Do not add information outside the provided context\n"
    f"7. If the context doesn't fully answer the question, acknowledge limitations\n\n"
    
    f"Provide a thorough, well-structured response:"
)


        # The exact API call depends on the Groq package version; adjust if needed.
        resp = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=512,
        )
        # Best-effort extraction of content:
        if resp and hasattr(resp, "choices") and len(resp.choices) > 0:
            # defensive: some SDKs return different shapes
            choice = resp.choices[0]
            if hasattr(choice, "message") and hasattr(choice.message, "content"):
                return choice.message.content
            elif hasattr(choice, "text"):
                return choice.text
        # fallback: try to stringify
        return str(resp)
    except Exception as e:
        # Don't crash the app on LLM errors — fall back to mock and optionally log
        # In production you would use logging.exception here
        print(f"[llm_client] Groq call failed: {e}")
        return None

def generate_answer(query: str, contexts: List[str]) -> str:
    """
    Generate an answer given a user query and retrieved contexts.

    Priority:
      1. If Groq SDK installed and GROQ_API_KEY present -> call Groq.
      2. Otherwise -> return the local mock summary.

    Args:
        query: The user's question.
        contexts: List of retrieved text chunks (top search results).

    Returns:
        str: The generated answer (either from Groq or the mock summarizer).
    """
    # Try to call Groq
    groq_result = _call_groq(query, contexts)
    if groq_result:
        return groq_result

    # Fallback to mock
    return _mock_answer_from_contexts(query, contexts)


