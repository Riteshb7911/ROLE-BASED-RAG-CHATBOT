

# 📘 **FinSolve — RBAC RAG Document Intelligence Chatbot**

A Role-Based Secure AI Assistant for Enterprise Document Understanding
(Built with FastAPI • Streamlit • FAISS • MiniLM • Groq LLM)

---

## 🧠 **Project Overview**

FinSolve is an enterprise-grade **Retrieval-Augmented Generation (RAG)** chatbot that answers user questions based on internal company documents.
It is designed to support **multiple departments**, **strict role-based access**, and **multi-format files** (Markdown, CSV, PDF).

The system ensures that each user only accesses the documents permitted for their role, using secure **RBAC (Role-Based Access Control)** enforced at the backend.

The pipeline uses:

* **Sentence Transformers** for embeddings
* **FAISS** for efficient vector similarity search
* **Groq LLM** (or a local mock fallback) for final answer generation
* **FastAPI** for backend logic & authentication
* **Streamlit** for a beautiful frontend chat experience

---

# 🏗️ **System Architecture**

```mermaid
graph TD
    A["🔐 User Login"] --> B{"🔍 RBAC Check"}
    B -->|✅ Valid| C["👤 Determine Role"]
    B -->|❌ Invalid| D["⛔ Access Denied"]
    
    C --> E["📁 Load Documents"]
    E --> F["🔄 Process Documents"]
    F --> G["🗃️ Build FAISS Index"]
    G --> H["💭 User Query"]
    H --> I["🔎 FAISS Search"]
    I --> J{"🤖 Groq Available?"}
    J -->|✅ Yes| K["🚀 Call Groq LLM"]
    J -->|❌ No| L["🔄 Mock Fallback"]
    K --> M["📝 Generate"]
    L --> M
    M --> N["📤 Return Answer"]
    
    %% GitHub's exact color palette
    style A fill:#238636,color:#ffffff
    style B fill:#f6f8fa,color:#1f2328
    style C fill:#8250df,color:#ffffff
    style D fill:#da3633,color:#ffffff
    style E fill:#0969da,color:#ffffff
    style F fill:#f6f8fa,color:#1f2328
    style G fill:#bf8700,color:#ffffff
    style H fill:#1f883d,color:#ffffff
    style I fill:#8250df,color:#ffffff
    style J fill:#f6f8fa,color:#1f2328
    style K fill:#0969da,color:#ffffff
    style L fill:#bf8700,color:#ffffff
    style M fill:#8250df,color:#ffffff
    style N fill:#238636,color:#ffffff
```

---

# 🔐 **Role-Based Access Control (RBAC)**

Each user is assigned a **role**, and that role gives access only to certain folders:

| Role            | Folders Accessible         |
| --------------- | -------------------------- |
| **finance**     | finance + general          |
| **hr**          | hr + general               |
| **engineering** | engineering + general      |
| **marketing**   | marketing + general        |
| **employee**    | general                    |
| **c_level**     | full access to all folders |

Backend validations ensure that users cannot manually request forbidden files.

---

# 🔍 **RAG pipeline**

The **RAG engine** (`rag_pipeline.py`) orchestrates:

### **1. Document Selection**

* Uses `role_manager.get_allowed_folders(role)`
* Or explicit files selected in Streamlit

### **2. Document Loading**

The `document_loader.py` module:

* Reads `.md` files directly
* Reads `.csv` and converts them to readable Markdown-style text
* Saves CSV → MD in `converted_md/`
* Returns structured data:

  ```json
  {"text": "...", "source": "finance/data.csv"}
  ```

### **3. Text Splitting**

Using `RecursiveCharacterTextSplitter`:

* `chunk_size = 1000`
* `chunk_overlap = 100`

Each chunk includes:

```json
{"text": "...", "source": "billing/report.md", "chunk_id": 0}
```

### **4. Embeddings**

Using MiniLM (`all-MiniLM-L6-v2`):

* Cached globally to avoid reloading
* Returns unit-normalized vectors for cosine search

### **5. FAISS Index**

* Built fresh for each query
* Uses `IndexFlatIP` (cosine similarity)

### **6. Query Embedding + Search**

* Embed user query
* Retrieve top-k chunk matches (default: 3)

### **7. LLM Answer Generation**

* If Groq API key available → calls Groq LLM
* Otherwise returns a structured mock answer summarizing top chunks

### **8. Final Output**

Returns:

```json
{
  "answer": "...",
  "sources": ["finance/report.md", "finance/costs.csv"],
  "confidence": null
}
```

---

# 📂 **Project Structure (Accurate)**

```
app/
│── main.py                     # FastAPI backend (auth + endpoints)
│── rag_pipeline.py             # Full RAG engine
│── role_manager.py             # RBAC logic
│── llm_client.py               # Groq / mock LLM client
│── users_db.json               # User credentials & roles
│
├── services/
│     └── chat_service.py       # Chat validation & process orchestrator
│
├── schemas/
│     └── chat_schema.py        # Pydantic models (ChatRequest, ChatResponse)
│
└── utils/
      ├── document_loader.py    # Loads .md/.csv, converts CSV → Markdown
      ├── text_splitter.py      # Chunking with RecursiveCharacterTextSplitter
      ├── embeddings.py         # Embeddings + FAISS helpers

resources/
└── data/
      ├── engineering/
      ├── finance/
      ├── hr/
      ├── marketing/
      └── general/

app.py                          # Streamlit frontend
chatbot.png                     # UI asset
requirements.txt                # Dependencies
.env                            # API keys (ignored)
```

---

# 🧑‍💻 **Backend Endpoints**

### **🔐 Login**

```
GET /login
Auth: Basic (username, password)
```

### **💬 Chat**

```
POST /chat
Body:
{
  "message": "...",
  "selected_files": ["hr/policies.md"]
}
```

### **🛠 Admin (C-Level only)**

```
POST    /users         # Create user
GET     /users         # List users
DELETE  /users/{name}  # Delete user
```

### **📁 User File Assignment**

C-level can assign specific files to users.

---

# 💻 **Streamlit UI Features**

* Secure login page with modern glassmorphism UI
* Chat interface with:

  * Chat history
  * Timestamps
  * Source documents
* Sidebar:

  * User info
  * Allowed documents list
  * Multiselect for targeted search
* C-Level Admin Panel:

  * Create users
  * Assign roles
  * Manage files

---

# 🧪 **How to Run**

### **1. Install dependencies**

```
pip install -r requirements.txt
```

### **2. Start FastAPI backend**

```
uvicorn app.main:app --reload
```

### **3. Start Streamlit frontend**

```
streamlit run app.py
```

---

# 👥 **Sample Users (Test Accounts)**

| Username | Password    | Role        |
| -------- | ----------- | ----------- |
| tony     | password123 | engineering |
| bruce    | securepass  | marketing   |
| sam      | financepass | finance     |
| natasha  | hrpass123   | hr          |
| nolan    | nolan123    | general     |

---

# ⭐ **Key Features**

* Secure HTTP Basic Authentication
* Strict RBAC enforcement at backend
* CSV → Markdown automatic conversion
* Full RAG pipeline with FAISS
* Groq LLM integration
* Role-specific file selection
* Admin panel for C-level users
* Clean and modern Streamlit UI

---

# 🔮 **Future Enhancements**

* Persistent FAISS index caching
* Better PDF extraction
* Analytics dashboard
* Hybrid RAG (RAG + SQL)
* Token usage & cost tracking


