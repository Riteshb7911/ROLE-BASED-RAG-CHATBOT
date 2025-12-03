# # app/role_manager.py
# """
# Role Manager for FinSolve RBAC Chatbot
# --------------------------------------
# This file defines which data folders each role can access.
# The chatbot will only read and retrieve documents from folders
# allowed by the user's role.
# """

# # 1️⃣ Define the base data folder path (inside app/resources/data)
# # You can adjust this later if you move data somewhere else.
# BASE_DATA_PATH = "D:\codebasics_rag_project\resources\data"

# # 2️⃣ Role-based access mapping
# # Each key = role name
# # Each value = list of folders (under BASE_DATA_PATH) that this role can access
# ROLE_ACCESS = {
#     # Finance team can see finance data + general info
#     "finance": ["finance", "general"],

#     # Marketing team can see marketing data + general info
#     "marketing": ["marketing", "general"],

#     # HR team can see HR data + general company info
#     "hr": ["hr", "general"],

#     # Engineering team can see engineering data + general info
#     "engineering": ["engineering", "general"],

#     # C-Level Executives have full access to everything
#     "c_level": ["finance", "marketing", "hr", "engineering", "general"],

#     # Regular employees only see public/general company data
#     "employee": ["general"],
# }

# # 3️⃣ Default role (for unknown users)
# # If a role isn't recognized, fall back to 'employee' level (general only)
# DEFAULT_ROLE = "employee"


#------------------------------------------------------------------------
# # app/role_manager.py
# """
# Role Manager for FinSolve RBAC Chatbot
# --------------------------------------
# This file defines which data folders each role can access.
# The chatbot will only read and retrieve documents from folders
# allowed by the user's role.
# """

# # 1️⃣ Define the base data folder path (inside app/resources/data)
# # You can adjust this later if you move data somewhere else.
# BASE_DATA_PATH = r"D:\codebasics_rag_project\resources\data"

# # 2️⃣ Role-based access mapping
# # Each key = role name
# # Each value = list of folders (under BASE_DATA_PATH) that this role can access
# ROLE_ACCESS = {
#     # Finance team can see finance data + general info
#     "finance": ["finance", "general"],

#     # Marketing team can see marketing data + general info
#     "marketing": ["marketing", "general"],

#     # HR team can see HR data + general company info
#     "hr": ["hr", "general"],

#     # Engineering team can see engineering data + general info
#     "engineering": ["engineering", "general"],

#     # C-Level Executives have full access to everything
#     "c_level": ["finance", "marketing", "hr", "engineering", "general"],

#     # Regular employees only see public/general company data
#     "employee": ["general"],
# }

# # 3️⃣ Default role (for unknown users)
# # If a role isn't recognized, fall back to 'employee' level (general only)
# DEFAULT_ROLE = "employee"


#-----------------------------------------------------------------------------------
# app/role_manager.py
# """
# Role Manager for FinSolve RBAC Chatbot
# -------------------------------------
# Responsibilities:
# - Keep the canonical mapping of role -> folders (ROLE_ACCESS).
# - Provide helper functions used by frontend/backend:
#     - get_allowed_folders(role)
#     - list_files_for_role(role, extensions=...)
#     - add_or_update_role(role, folders)         # admin-only (runtime only)
#     - role_access_message(role)
# Notes:
# - This module does NOT store users. Users live in your auth/user store.
# - Runtime role additions are ephemeral (in-memory). Persist to DB/file for production.
# """

# from pathlib import Path
# from typing import List, Dict, Optional

# # base data path (same as your original)
# BASE_DATA_PATH = Path(r"D:\codebasics_rag_project\resources\data")

# # initial role -> folders mapping (lowercase keys)
# ROLE_ACCESS: Dict[str, List[str]] = {
#     "finance": ["finance", "general"],
#     "marketing": ["marketing", "general"],
#     "hr": ["hr", "general"],
#     "engineering": ["engineering", "general"],
#     "c_level": ["finance", "marketing", "hr", "engineering", "general"],
#     "employee": ["general"],
# }

# DEFAULT_ROLE = "employee"


# # -------------------------
# # Helper utilities
# # -------------------------
# def _normalize_role(role: Optional[str]) -> str:
#     if not role:
#         return DEFAULT_ROLE
#     return role.strip().lower()


# def get_allowed_folders(role: Optional[str]) -> List[Path]:
#     """
#     Return absolute Path objects for folders allowed for the role.

#     For roles in FULL_ACCESS_ROLES (by default 'c_level'), return all existing
#     first-level subfolders under BASE_DATA_PATH so they effectively have full access.
#     For other roles, use the ROLE_ACCESS mapping as before (skipping non-existent folders).
#     """
#     role_norm = _normalize_role(role)

#     # Roles that should have access to all folders under BASE_DATA_PATH
#     FULL_ACCESS_ROLES = {"c_level", "admin", "superuser"}

#     base_resolved = BASE_DATA_PATH.resolve()

#     # If role has full access, return all first-level subdirectories that exist
#     if role_norm in FULL_ACCESS_ROLES:
#         folders: List[Path] = []
#         try:
#             for p in base_resolved.iterdir():
#                 # Only include real directories (skip files) and resolve them
#                 if p.is_dir():
#                     try:
#                         p_res = p.resolve()
#                         # Safety: ensure resolved path is still under base_resolved
#                         if str(p_res).startswith(str(base_resolved)):
#                             folders.append(p_res)
#                     except Exception:
#                         # ignore problematic dirs (permission issues, etc.)
#                         continue
#         except Exception:
#             # On filesystem error, fallback to empty list (caller will handle no-docs case)
#             return []
#         # sort for determinism (helps UI/tests)
#         return sorted(folders, key=lambda x: x.name.lower())

#     # Existing behavior for regular roles
#     folder_names = ROLE_ACCESS.get(role_norm, ROLE_ACCESS.get(DEFAULT_ROLE, []))
#     folders = []
#     for name in folder_names:
#         candidate = BASE_DATA_PATH / name
#         try:
#             candidate_resolved = candidate.resolve()
#         except Exception:
#             continue
#         # Safety: ensure candidate is inside base path
#         if str(candidate_resolved).startswith(str(base_resolved)):
#             folders.append(candidate_resolved)
#     return sorted(folders, key=lambda x: x.name.lower())



# def list_files_for_role(role: Optional[str], extensions: Optional[List[str]] = None) -> List[Path]:
#     """
#     List files present in all allowed folders for a given role.
#     `extensions` - list like ['.pdf', '.txt'] to filter; None => no filter.
#     Returns a sorted list of Paths.
#     """
#     allowed = get_allowed_folders(role)
#     files = []
#     exts = set(e.lower() for e in extensions) if extensions else None
#     for folder in allowed:
#         if not folder.exists() or not folder.is_dir():
#             continue
#         for p in folder.iterdir():
#             if p.is_file():
#                 if exts:
#                     if p.suffix.lower() in exts:
#                         files.append(p)
#                 else:
#                     files.append(p)
#     # sort by name for deterministic UI
#     files_sorted = sorted(files, key=lambda p: p.name.lower())
#     return files_sorted


# def role_access_message(role: Optional[str]) -> str:
#     r = _normalize_role(role)
#     if r == DEFAULT_ROLE:
#         return "You have access to public/general documents."
#     # nice human readable role -> message
#     return f"You have access to documents related to the **{r.upper()}** role."


# # -------------------------
# # Admin runtime operations (ephemeral)
# # -------------------------
# def add_or_update_role(role: str, folders: List[str]) -> None:
#     """
#     Add or update a role mapping at runtime.
#     WARNING: This only updates the in-memory ROLE_ACCESS dict (ephemeral).
#     Persist externally if you want it to survive restarts.
#     """
#     key = _normalize_role(role)
#     # sanitize folder names (no path separators, only folder names relative to BASE_DATA_PATH)
#     safe_folders = []
#     for f in folders:
#         f_clean = f.strip().lower()
#         # disallow empty, parent traversal, or absolute paths
#         if not f_clean or "/" in f_clean or "\\" in f_clean or f_clean.startswith(("..", "/")):
#             continue
#         safe_folders.append(f_clean)
#     if not safe_folders:
#         raise ValueError("No valid folder names provided.")
#     ROLE_ACCESS[key] = safe_folders


# def role_exists(role: str) -> bool:
#     return _normalize_role(role) in ROLE_ACCESS

#-----------------------------------------------------------------
# app/role_manager.py
"""
Role Manager for FinSolve RBAC Chatbot
-------------------------------------
Responsibilities:
- Keep the canonical mapping of role -> folders (ROLE_ACCESS).
- Provide helper functions used by frontend/backend:
    - get_allowed_folders(role)
    - list_files_for_role(role, extensions=...)
    - add_or_update_role(role, folders)         # admin-only (runtime only)
    - role_access_message(role)
Notes:
- This module does NOT store users. Users live in your auth/user store.
- Runtime role additions are ephemeral (in-memory). Persist to DB/file for production.
"""

from pathlib import Path
from typing import List, Dict, Optional
import logging
import re

logger = logging.getLogger(__name__)
logger.addHandler(logging.NullHandler())

# base data path (same as your original)
BASE_DATA_PATH = Path(r"D:\codebasics_rag_project\resources\data")

# initial role -> folders mapping (lowercase keys)
ROLE_ACCESS: Dict[str, List[str]] = {
    "finance": ["finance", "general"],
    "marketing": ["marketing", "general"],
    "hr": ["hr", "general"],
    "engineering": ["engineering", "general"],
    # keep c_level mapping for backward compatibility, but c_level will be treated as full-access by get_allowed_folders
    "c_level": ["finance", "marketing", "hr", "engineering", "general"],
    "employee": ["general"],
}

DEFAULT_ROLE = "employee"


# -------------------------
# Helper utilities
# -------------------------
def _normalize_role(role: Optional[str]) -> str:
    """
    Normalize role string: None -> DEFAULT_ROLE.
    Lowercase, strip whitespace, replace spaces/hyphens with underscore,
    and remove any non-alphanumeric or underscore characters.
    Examples:
      "C-Level" -> "c_level"
      " c level " -> "c_level"
      "Admin" -> "admin"
    """
    if not role:
        return DEFAULT_ROLE
    s = str(role).strip().lower()
    s = s.replace("-", " ").replace(".", " ")
    s = re.sub(r"\s+", "_", s)          # spaces -> underscore
    s = re.sub(r"[^\w_]", "", s)        # keep only alnum and underscore
    if not s:
        return DEFAULT_ROLE
    return s


def get_allowed_folders(role: Optional[str]) -> List[Path]:
    """
    Return absolute Path objects for folders allowed for the role.

    - Roles listed (or aliased) in FULL_ACCESS_ALIASES get all first-level
      subfolders under BASE_DATA_PATH (full access).
    - Other roles use ROLE_ACCESS mapping; non-existent folders are skipped.
    - Always returns resolved Path objects sorted by folder name.
    """
    role_norm = _normalize_role(role)

    # Aliases that should be treated as full-access (add names you use)
    FULL_ACCESS_ALIASES = {"c_level", "clevel", "c-level", "admin", "superuser", "ceo", "admin_user"}

    base_resolved = BASE_DATA_PATH.resolve()

    # If role is admin-like, return all first-level subdirectories under base
    if role_norm in FULL_ACCESS_ALIASES:
        folders: List[Path] = []
        try:
            for p in base_resolved.iterdir():
                if p.is_dir():
                    try:
                        p_res = p.resolve()
                        # ensure resolved path is inside the base path (safety)
                        if str(p_res).startswith(str(base_resolved)):
                            folders.append(p_res)
                    except Exception:
                        # skip problematic directories
                        logger.debug("Skipping problematic dir during full-access gather: %s", p, exc_info=True)
                        continue
        except Exception:
            logger.exception("Failed iterating BASE_DATA_PATH for full-access; returning empty list.")
            return []
        return sorted(folders, key=lambda x: x.name.lower())

    # Non-admin roles: use ROLE_ACCESS mapping (folder names relative to base)
    folder_names = ROLE_ACCESS.get(role_norm, ROLE_ACCESS.get(DEFAULT_ROLE, []))
    folders: List[Path] = []
    for name in folder_names:
        try:
            candidate = (BASE_DATA_PATH / name).resolve()
        except Exception:
            logger.debug("Failed resolving candidate folder %s for role %s", name, role_norm, exc_info=True)
            continue
        # Safety: ensure candidate is inside base path
        if str(candidate).startswith(str(base_resolved)):
            folders.append(candidate)
    return sorted(folders, key=lambda x: x.name.lower())


def list_files_for_role(role: Optional[str], extensions: Optional[List[str]] = None) -> List[Path]:
    """
    List files present in all allowed folders for a given role.
    `extensions` - list like ['.pdf', '.txt'] to filter; None => no filter.
    Returns a sorted list of Paths.
    """
    allowed = get_allowed_folders(role)
    files = []
    exts = set(e.lower() for e in extensions) if extensions else None
    for folder in allowed:
        if not folder.exists() or not folder.is_dir():
            continue
        for p in folder.iterdir():
            if p.is_file():
                if exts:
                    if p.suffix.lower() in exts:
                        files.append(p)
                else:
                    files.append(p)
    # sort by name for deterministic UI
    files_sorted = sorted(files, key=lambda p: p.name.lower())
    return files_sorted


def role_access_message(role: Optional[str]) -> str:
    r = _normalize_role(role)
    if r == DEFAULT_ROLE:
        return "You have access to public/general documents."
    # human readable role -> message
    return f"You have access to documents related to the **{r.upper()}** role."


# -------------------------
# Admin runtime operations (ephemeral)
# -------------------------
def add_or_update_role(role: str, folders: List[str]) -> None:
    """
    Add or update a role mapping at runtime.
    WARNING: This only updates the in-memory ROLE_ACCESS dict (ephemeral).
    Persist externally if you want it to survive restarts.
    """
    key = _normalize_role(role)
    # sanitize folder names (no path separators, only folder names relative to BASE_DATA_PATH)
    safe_folders = []
    for f in folders:
        f_clean = f.strip().lower()
        # disallow empty, parent traversal, or absolute paths
        if not f_clean or "/" in f_clean or "\\" in f_clean or f_clean.startswith(("..", "/")):
            continue
        safe_folders.append(f_clean)
    if not safe_folders:
        raise ValueError("No valid folder names provided.")
    ROLE_ACCESS[key] = safe_folders


def role_exists(role: str) -> bool:
    return _normalize_role(role) in ROLE_ACCESS
