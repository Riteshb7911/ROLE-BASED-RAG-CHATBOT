# # app/services/chat_service.py
# # Service layer: small wrapper between API (main.py) and the RAG pipeline.
# # Keeps API thin and centralizes business logic like input validation and logging.

# from typing import Dict, Any
# from app.rag_pipeline import process_query

# def handle_chat_request(username: str, role: str, query: str) -> Dict[str, Any]:
#     """
#     Validate inputs, call the RAG pipeline, and return a standardized result.
#     Returns a dict with keys: "answer" (str) and "sources" (List[str]).
#     """
#     # Basic validation: ensure query is non-empty
#     if not isinstance(query, str) or not query.strip():
#         return {"answer": "Please provide a valid question.", "sources": []}

#     # Optional: you can add role-based business rules here (e.g., deny specific queries)
#     # For now, we delegate core RBAC to the rag_pipeline which uses the role to load docs.

#     # Call the RAG pipeline which does load -> split -> embed -> search -> answer
#     result = process_query(role=role, query=query)

#     # Ensure the result has the expected shape
#     answer = result.get("answer", "No answer returned by the RAG pipeline.")
#     sources = result.get("sources", [])

#     # Add optional metadata (username) for future logging or auditing if needed
#     return {"answer": answer, "sources": sources}

#-----------------------------------------------------------------------------------
# app/services/chat_service.py
from typing import Dict, Any, List, Optional
from pathlib import Path

from app.rag_pipeline import process_query
from app.role_manager import get_allowed_folders, BASE_DATA_PATH

# small helper: safe resolve and join
def _resolve_and_validate_files(selected_files: List[str], allowed_dirs: List[Path]) -> List[Path]:
    """
    Convert user-selected relative paths (like "hr/policy.pdf") into Path objects,
    resolve them, and validate they live under BASE_DATA_PATH and inside one of allowed_dirs.
    """
    resolved = []
    base_resolved = Path(BASE_DATA_PATH).resolve()
    allowed_resolved = [p.resolve() for p in allowed_dirs]

    for rel in selected_files:
        # Defensive cleaning
        rel_clean = rel.strip().lstrip("/\\")
        candidate = (base_resolved / rel_clean).resolve()
        # ensure candidate is under base path
        if not str(candidate).startswith(str(base_resolved)):
            # suspicious path (directory traversal) -> skip
            continue
        # ensure candidate belongs to one of allowed directories
        if not any(str(candidate).startswith(str(a)) for a in allowed_resolved):
            # file not allowed for this role
            continue
        if candidate.exists() and candidate.is_file():
            resolved.append(candidate)
    return resolved

def handle_chat_request(
    username: str,
    role: str,
    query: str,
    selected_files: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
    Validate inputs, compute allowed files (server-side), call RAG pipeline.
    - selected_files: optional list of relative file paths (strings) chosen by user in UI,
      e.g. ["hr/policy.pdf", "hr/payroll.csv"].
    """

    # Basic validation
    if not isinstance(query, str) or not query.strip():
        return {"answer": "Please provide a valid question.", "sources": [], "confidence": 0.0}

    # Get allowed folders for this role (Paths)
    allowed_folders = get_allowed_folders(role)

    # If user selected explicit files, validate & resolve them; otherwise allow pipeline to use role folders
    if selected_files:
        validated_files = _resolve_and_validate_files(selected_files, allowed_folders)
        if not validated_files:
            return {"answer": "No permitted files were selected. Please choose files you have access to.", "sources": [], "confidence": 0.0}
        # pass only these files to the retriever
        query_result = process_query(role=role, query=query, allowed_file_paths=[str(p) for p in validated_files])
    else:
        # no selected files -> let pipeline use entire role folders (server enforced)
        # Here we pass allowed_folders as paths for the retriever to search
        query_result = process_query(role=role, query=query, allowed_dirs=[str(p) for p in allowed_folders])

    # Ensure result structure
    answer = query_result.get("answer", "No answer returned.")
    sources = query_result.get("sources", [])
    confidence = query_result.get("confidence", None)  # optional numeric score

    # Optionally, apply post-processing: short answers, redact sensitive fields, trim length, etc.
    return {"answer": answer, "sources": sources, "confidence": confidence}
