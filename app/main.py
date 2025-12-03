# # app/main.py
# # ------------------------------------------------------------
# # This is the entry point of the FinSolve RBAC RAG Chatbot API.
# # It handles authentication and defines the /chat endpoint.
# # ------------------------------------------------------------

# from typing import Dict
# from fastapi import FastAPI, HTTPException, Depends, Body
# from fastapi.security import HTTPBasic, HTTPBasicCredentials
# from pydantic import BaseModel
# from app.services.chat_service import handle_chat_request  # We'll build this next

# # 1️⃣ Create FastAPI instance
# app = FastAPI(title="FinSolve RBAC RAG Chatbot")

# # 2️⃣ Setup HTTP Basic authentication
# security = HTTPBasic()

# # 3️⃣ Dummy user database with roles
# users_db: Dict[str, Dict[str, str]] = {
#     "Tony": {"password": "password123", "role": "engineering"},
#     "Bruce": {"password": "securepass", "role": "marketing"},
#     "Sam": {"password": "financepass", "role": "finance"},
#     "Peter": {"password": "pete123", "role": "engineering"},
#     "Sid": {"password": "sidpass123", "role": "marketing"},
#     "Natasha": {"password": "hrpass123", "role": "hr"},
#     "Ritesh": {"password": "ritesh123", "role": " c_level"}
   
# }

# # 4️⃣ Authentication function
# def authenticate(credentials: HTTPBasicCredentials = Depends(security)):
#     """
#     Validates user credentials from HTTP Basic Auth header.
#     If valid → returns user info; else → raises 401 Unauthorized.
#     """
#     username = credentials.username
#     password = credentials.password
#     user = users_db.get(username)

#     if not user or user["password"] != password:
#         raise HTTPException(status_code=401, detail="Invalid credentials")

#     return {"username": username, "role": user["role"]}

# # 5️⃣ Define the Pydantic model for /chat body
# class ChatRequest(BaseModel):
#     message: str

# # 6️⃣ Login endpoint
# @app.get("/login")
# def login(user=Depends(authenticate)):
#     return {"message": f"Welcome {user['username']}!", "role": user["role"]}

# # 7️⃣ Test endpoint (to verify login works)
# @app.get("/test")
# def test(user=Depends(authenticate)):
#     return {"message": f"Hello {user['username']}! You can now chat.", "role": user["role"]}

# # 8️⃣ Chat endpoint
# @app.post("/chat")
# def chat(user=Depends(authenticate), payload: ChatRequest = Body(...)):
#     username = user["username"]
#     role = user["role"]
#     query = payload.message

#     # Call RAG logic (next file)
#     result = handle_chat_request(username=username, role=role, query=query)

#     return {
#         "username": username,
#         "role": role,
#         "query": query,
#         "answer": result.get("answer"),
#         "sources": result.get("sources", [])
#     }
#------------------------------------------------------------------
# 
# # app/main.py
# # ------------------------------------------------------------
# # FinSolve RBAC RAG Chatbot API (entry point)
# # Handles authentication and defines the /chat endpoint.
# # ------------------------------------------------------------

# from typing import Dict, Optional, List
# from fastapi import FastAPI, HTTPException, Depends, Body, status
# from fastapi.security import HTTPBasic, HTTPBasicCredentials
# from pydantic import BaseModel
# import secrets
# import json
# import os

# from app.services.chat_service import handle_chat_request  # your RAG handler
# from app.role_manager import get_allowed_folders  # optional: used for logging / sanity

# app = FastAPI(title="FinSolve RBAC RAG Chatbot")

# security = HTTPBasic()

# # -------------------------
# # Simple in-memory users DB (KEEP existing users here)
# # -------------------------
# # NOTE: kept as in-memory for dev. Persist to DB for production.
# # Usernames are normalized to lowercase for consistent lookups.

# USERS_DB_FILE = "users_db.json"

# def load_users_from_file():
#     global users_db
#     if os.path.exists(USERS_DB_FILE):
#         try:
#             with open(USERS_DB_FILE, "r") as f:
#                 users_db = json.load(f)
#         except:
#             pass  # if file corrupted, fallback to default users

# def save_users_to_file():
#     try:
#         with open(USERS_DB_FILE, "w") as f:
#             json.dump(users_db, f, indent=2)
#     except:
#         pass

# users_db: Dict[str, Dict[str, str]] = {
#     "tony": {"password": "password123", "role": "engineering"},
#     "bruce": {"password": "securepass", "role": "marketing"},
#     "sam": {"password": "financepass", "role": "finance"},
#     "peter": {"password": "pete123", "role": "engineering"},
#     "sid": {"password": "sidpass123", "role": "marketing"},
#     "natasha": {"password": "hrpass123", "role": "hr"},
#     "ritesh": {"password": "ritesh123", "role": "c_level"},  # fixed stray space
# }

# # -------------------------
# # In-memory map for per-user allowed files (optional feature)
# # Keys: username -> List[str] (relative file paths like "hr/policy.md")
# # This is ephemeral; persist to DB for production.
# # -------------------------
# user_files_map: Dict[str, List[str]] = {}

# # -------------------------
# # Utility normalizers
# # -------------------------
# def _normalize_username(u: Optional[str]) -> str:
#     if not u:
#         return ""
#     return u.strip().lower()

# def _normalize_role(r: Optional[str]) -> str:
#     if not r:
#         return "employee"
#     return r.strip().lower()

# # -------------------------
# # Auth helper
# # -------------------------
# def authenticate(credentials: HTTPBasicCredentials = Depends(security)):
#     """
#     Validate HTTP Basic credentials. Returns user dict {username, role}.
#     Raises 401 if invalid.
#     """
#     username = _normalize_username(credentials.username)
#     password = credentials.password or ""

#     user = users_db.get(username)
#     if not user:
#         raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

#     # Use constant-time comparison for password (still plaintext here; replace with hash in prod)
#     if not secrets.compare_digest(user.get("password", ""), password):
#         raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

#     return {"username": username, "role": _normalize_role(user.get("role", "employee"))}

# # -------------------------
# # Pydantic models
# # -------------------------
# class ChatRequest(BaseModel):
#     message: str
#     # Optional list of relative file paths (e.g. "hr/leave_policy.pdf") the client selected.
#     # If provided, the backend will validate these files belong to the user's allowed folders
#     # and will restrict retrieval to them.
#     selected_files: Optional[List[str]] = None

# class NewUser(BaseModel):
#     username: str
#     password: str
#     role: str

# class UserFilesPayload(BaseModel):
#     files: List[str]

# # -------------------------
# # Admin check dependency
# # -------------------------
# def require_c_level(user = Depends(authenticate)):
#     """Dependency that raises 403 unless role is c_level."""
#     if user["role"] != "c_level":
#         raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
#     return user

# # -------------------------
# # Public endpoints
# # -------------------------
# @app.get("/login")
# def login(user = Depends(authenticate)):
#     return {"message": f"Welcome {user['username']}!", "role": user["role"]}

# @app.get("/test")
# def test(user = Depends(authenticate)):
#     return {"message": f"Hello {user['username']}! You can now chat.", "role": user["role"]}

# @app.post("/chat")
# def chat(user = Depends(authenticate), payload: ChatRequest = Body(...)):
#     """
#     Authenticates user, optionally accepts selected_files from the client,
#     and forwards request to handle_chat_request. The service layer validates
#     selected_files and enforces RBAC server-side.
#     """
#     username = user["username"]
#     role = user["role"]
#     query = payload.message
#     selected_files = payload.selected_files  # may be None or list of relative paths

#     # Forward to service layer. handle_chat_request will validate selected_files.
#     result = handle_chat_request(username=username, role=role, query=query, selected_files=selected_files)

#     return {
#         "username": username,
#         "role": role,
#         "query": query,
#         "answer": result.get("answer"),
#         "sources": result.get("sources", []),
#         "confidence": result.get("confidence", None),
#     }

# # -------------------------
# # Admin endpoints (in-memory user management)
# # -------------------------
# @app.post("/users", dependencies=[Depends(require_c_level)])
# def add_user(new: NewUser):
#     uname = _normalize_username(new.username)
#     if not uname:
#         raise HTTPException(status_code=400, detail="Invalid username")
#     if uname in users_db:
#         raise HTTPException(status_code=400, detail="User already exists")
#     # NOTE: store hashed passwords in production. This is in-memory plaintext for dev only.
#     users_db[uname] = {"password": new.password, "role": _normalize_role(new.role)}
#     load_users_from_file()
#     save_users_to_file()
#     return {"message": f"User '{uname}' created", "user": {"username": uname, "role": users_db[uname]["role"]}}

# @app.get("/users", dependencies=[Depends(require_c_level)])
# def list_users():
#     # Return usernames and roles (no passwords)
#     return [{"username": u, "role": users_db[u]["role"]} for u in sorted(users_db.keys())]

# @app.delete("/users/{username}", dependencies=[Depends(require_c_level)])
# def delete_user(username: str):
#     uname = _normalize_username(username)
#     if uname not in users_db:
#         raise HTTPException(status_code=404, detail="User not found")
#     users_db.pop(uname)
#     # Also remove any stored file map for that user
#     user_files_map.pop(uname, None)
#     save_users_to_file() 
#     return {"message": f"Deleted user '{uname}'"}

# # -------------------------
# # New endpoints: per-user allowed files
# # - POST /users/{username}/files  (C-LEVEL only)  -> set allowed file list for a user
# # - GET  /users/{username}/files  (C-LEVEL only)  -> get allowed file list for a user
# # These are minimal, in-memory helpers your Streamlit frontend can use.
# # -------------------------
# @app.post("/users/{username}/files", dependencies=[Depends(require_c_level)])
# def set_user_files(username: str, payload: UserFilesPayload):
#     """
#     Save a list of relative file paths allowed for `username`.
#     Example payload: {"files": ["hr/leave_policy.md", "finance/q1_report.pdf"]}
#     """
#     uname = _normalize_username(username)
#     if not uname:
#         raise HTTPException(status_code=400, detail="Invalid username")

#     # You may want to validate file paths here (ensure they are under BASE_DATA_PATH or allowed folders).
#     # For now we accept any strings; frontend should supply relative paths (folder/file.ext).
#     user_files_map[uname] = payload.files
#     return {"message": f"Assigned {len(payload.files)} files for user '{uname}'", "files": payload.files}

# @app.get("/users/{username}/files", dependencies=[Depends(require_c_level)])
# def get_user_files(username: str):
#     uname = _normalize_username(username)
#     if not uname:
#         raise HTTPException(status_code=400, detail="Invalid username")
#     files = user_files_map.get(uname, [])
#     return {"username": uname, "files": files}

# # -------------------------
# # Health
# # -------------------------
# @app.get("/")
# def root():
#     return {"status": "ok", "service": "FinSolve RBAC RAG Chatbot"}

# # -------------------------
# # Notes:
# # - Always enforce RBAC server-side (we compute allowed_folders above).
# # - Replace plaintext passwords with hashes (bcrypt/argon2) for prod.
# # - Persist users_db and user_files_map to a proper datastore for production.
# # - You can change `handle_chat_request` signature if your retriever expects different params.
# # -------------------------

#------------------------------------------------------------------------------------------
# app/main.py
# ------------------------------------------------------------
# FinSolve RBAC RAG Chatbot API (entry point)
# Handles authentication and defines the /chat endpoint.
# ------------------------------------------------------------

from typing import Dict, Optional, List
from fastapi import FastAPI, HTTPException, Depends, Body, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import BaseModel
import secrets
import json
import os

from pathlib import Path


from app.services.chat_service import handle_chat_request
from app.role_manager import get_allowed_folders

app = FastAPI(title="FinSolve RBAC RAG Chatbot")
security = HTTPBasic()

# -------------------------
# Users persistence config
# -------------------------
USERS_DB_FILE = Path(r"D:\codebasics_rag_project\app\users_db.json").resolve()
print("USERS_DB_FILE =", USERS_DB_FILE)

def load_users_from_file():
    """Load users from JSON file - completely replace in-memory users_db"""
    global users_db
    try:
        if os.path.exists(USERS_DB_FILE):
            with open(USERS_DB_FILE, "r", encoding="utf-8") as f:
                file_data = json.load(f)
            
            if isinstance(file_data, dict):
                # Normalize all usernames to lowercase
                normalized_users = {}
                for username, user_data in file_data.items():
                    normalized_username = username.strip().lower()
                    normalized_users[normalized_username] = {
                        "password": user_data.get("password", ""),
                        "role": user_data.get("role", "employee")
                    }
                users_db = normalized_users
                print(f"[load_users_from_file] Successfully loaded {len(users_db)} users from file")
                print(f"[load_users_from_file] Users: {list(users_db.keys())}")
                return True
            else:
                print("[load_users_from_file] Invalid file format, using empty database")
                users_db = {}
                return False
        else:
            print("[load_users_from_file] No users file found, starting with empty database")
            users_db = {}
            return False
    except Exception as e:
        print(f"[load_users_from_file] Error loading users: {e}")
        users_db = {}
        return False

def save_users_to_file():
    """Save current users to JSON file"""
    try:
        with open(USERS_DB_FILE, "w", encoding="utf-8") as f:
            json.dump(users_db, f, indent=2, ensure_ascii=False)
        print(f"[save_users_to_file] Successfully saved {len(users_db)} users to file")
        print(f"[save_users_to_file] Current users: {list(users_db.keys())}")
        return True
    except Exception as e:
        print(f"[save_users_to_file] Error saving users: {e}")
        return False

# Initialize users_db by loading from file
users_db: Dict[str, Dict[str, str]] = {}
load_users_from_file()

# -------------------------
# In-memory map for per-user allowed files
# -------------------------
user_files_map: Dict[str, List[str]] = {}

# -------------------------
# Utility normalizers
# -------------------------
def _normalize_username(u: Optional[str]) -> str:
    if not u:
        return ""
    return u.strip().lower()

def _normalize_role(r: Optional[str]) -> str:
    if not r:
        return "employee"
    return r.strip().lower()

# -------------------------
# Auth helper with debug logging
# -------------------------
def authenticate(credentials: HTTPBasicCredentials = Depends(security)):
    """
    Validate HTTP Basic credentials. Returns user dict {username, role}.
    Raises 401 if invalid.
    """
    username = _normalize_username(credentials.username)
    password = credentials.password or ""

    print(f"🔐 [authenticate] Login attempt for user: '{username}'")
    print(f"🔐 [authenticate] Available users in memory: {list(users_db.keys())}")
    print(f"🔐 [authenticate] Users file exists: {os.path.exists(USERS_DB_FILE)}")

    # Double-check file content
    if os.path.exists(USERS_DB_FILE):
        try:
            with open(USERS_DB_FILE, "r", encoding="utf-8") as f:
                file_content = json.load(f)
            print(f"🔐 [authenticate] Users in file: {list(file_content.keys())}")
        except Exception as e:
            print(f"🔐 [authenticate] Error reading file: {e}")

    user = users_db.get(username)
    if not user:
        print(f"❌ [authenticate] User '{username}' not found in database")
        print(f"❌ [authenticate] Available users: {list(users_db.keys())}")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    print(f"🔐 [authenticate] Found user: {username}")
    print(f"🔐 [authenticate] Expected password: '{user.get('password')}'")
    print(f"🔐 [authenticate] Provided password: '{password}'")

    # Use constant-time comparison for password
    if not secrets.compare_digest(user.get("password", ""), password):
        print(f"❌ [authenticate] Password mismatch for user '{username}'")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    print(f"✅ [authenticate] Successful login for user '{username}' with role '{user.get('role')}'")
    return {"username": username, "role": _normalize_role(user.get("role", "employee"))}

# -------------------------
# Pydantic models
# -------------------------
class ChatRequest(BaseModel):
    message: str
    selected_files: Optional[List[str]] = None

class NewUser(BaseModel):
    username: str
    password: str
    role: str

class UserFilesPayload(BaseModel):
    files: List[str]

# -------------------------
# Admin check dependency
# -------------------------
def require_c_level(user = Depends(authenticate)):
    """Dependency that raises 403 unless role is c_level."""
    if user["role"] != "c_level":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    return user

# -------------------------
# Public endpoints
# -------------------------
@app.get("/login")
def login(user = Depends(authenticate)):
    return {"message": f"Welcome {user['username']}!", "role": user["role"]}

@app.get("/test")
def test(user = Depends(authenticate)):
    return {"message": f"Hello {user['username']}! You can now chat.", "role": user["role"]}

@app.post("/chat")
def chat(user = Depends(authenticate), payload: ChatRequest = Body(...)):
    username = user["username"]
    role = user["role"]
    query = payload.message
    selected_files = payload.selected_files

    result = handle_chat_request(username=username, role=role, query=query, selected_files=selected_files)

    return {
        "username": username,
        "role": role,
        "query": query,
        "answer": result.get("answer"),
        "sources": result.get("sources", []),
        "confidence": result.get("confidence", None),
    }

# -------------------------
# Admin endpoints - FIXED
# -------------------------
@app.post("/users", dependencies=[Depends(require_c_level)])
def add_user(new: NewUser):
    uname = _normalize_username(new.username)
    if not uname:
        raise HTTPException(status_code=400, detail="Invalid username")
    if uname in users_db:
        raise HTTPException(status_code=400, detail="User already exists")
    
    print(f"➕ [add_user] Adding new user: '{uname}' with role '{new.role}'")
    
    # Add new user to in-memory database
    users_db[uname] = {"password": new.password, "role": _normalize_role(new.role)}
    
    # Save to file immediately - DON'T call load_users_from_file() here!
    save_users_to_file()
    
    print(f"✅ [add_user] Successfully added user: '{uname}'")
    print(f"✅ [add_user] Current users in memory: {list(users_db.keys())}")
    
    return {"message": f"User '{uname}' created", "user": {"username": uname, "role": users_db[uname]["role"]}}

@app.get("/users", dependencies=[Depends(require_c_level)])
def list_users():
    return [{"username": u, "role": users_db[u]["role"]} for u in sorted(users_db.keys())]

@app.delete("/users/{username}", dependencies=[Depends(require_c_level)])
def delete_user(username: str):
    uname = _normalize_username(username)
    if uname not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    users_db.pop(uname)
    user_files_map.pop(uname, None)
    
    # Save to file immediately
    save_users_to_file()
    
    print(f"✅ [delete_user] Successfully deleted user: '{uname}'")
    return {"message": f"Deleted user '{uname}'"}

# -------------------------
# Debug endpoint to check current state
# -------------------------
@app.get("/debug/users")
def debug_users():
    """Debug endpoint to see current users state"""
    file_users = {}
    if os.path.exists(USERS_DB_FILE):
        try:
            with open(USERS_DB_FILE, "r", encoding="utf-8") as f:
                file_users = json.load(f)
        except Exception as e:
            file_users = {"error": str(e)}
    
    return {
        "memory_users_count": len(users_db),
        "memory_users": list(users_db.keys()),
        "file_users_count": len(file_users) if isinstance(file_users, dict) else 0,
        "file_users": list(file_users.keys()) if isinstance(file_users, dict) else file_users,
        "users_file_exists": os.path.exists(USERS_DB_FILE),
        "users_file_path": os.path.abspath(USERS_DB_FILE)
    }

# -------------------------
# File management endpoints
# -------------------------
@app.post("/users/{username}/files", dependencies=[Depends(require_c_level)])
def set_user_files(username: str, payload: UserFilesPayload):
    uname = _normalize_username(username)
    if not uname:
        raise HTTPException(status_code=400, detail="Invalid username")

    user_files_map[uname] = payload.files
    return {"message": f"Assigned {len(payload.files)} files for user '{uname}'", "files": payload.files}

@app.get("/users/{username}/files", dependencies=[Depends(require_c_level)])
def get_user_files(username: str):
    uname = _normalize_username(username)
    if not uname:
        raise HTTPException(status_code=400, detail="Invalid username")
    files = user_files_map.get(uname, [])
    return {"username": uname, "files": files}

# -------------------------
# Health endpoint
# -------------------------
@app.get("/")
def root():
    return {"status": "ok", "service": "FinSolve RBAC RAG Chatbot", "total_users": len(users_db)}

# -------------------------
# Force reload endpoint for testing
# -------------------------
@app.post("/debug/reload-users")
def reload_users():
    """Force reload users from file (for testing only)"""
    result = load_users_from_file()
    return {"message": "Users reloaded", "success": result, "users": list(users_db.keys())}