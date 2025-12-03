# # app.py
# """
# FinSolve AI Assistant - Optimized Version
# Light pastel theme with enhanced performance
# """
# import streamlit as st
# import requests
# from datetime import datetime
# import os

# API_URL = "http://127.0.0.1:8000"
# st.set_page_config(
#     page_title="FinSolve AI Assistant", 
#     layout="wide", 
#     page_icon="🤖", 
#     initial_sidebar_state="collapsed"
# )

# # ---------------------------
# # Optimized CSS (reduced duplication)
# # ---------------------------
# st.markdown("""
# <style>
#     .stApp { background: linear-gradient(135deg, #b3e5fc 0%, #c8d9ff 50%, #e3d7ff 100%); }
#     .hero { display:flex; gap:28px; align-items:center; padding:28px 12px; }
#     @media (max-width:900px) { .hero { flex-direction:column; } }
    
#     .login-card { 
#         background: rgba(255,255,255,0.92); border-radius:16px; padding:28px; 
#         box-shadow:0 12px 30px rgba(18,35,60,0.07); max-width:440px;
#     }
#     .stButton>button {
#         background: linear-gradient(90deg,#7aa9ff,#b48aff) !important; 
#         border-radius:10px; border:none !important;
#     }
#     .chat-wrapper { 
#         max-width:1100px; margin:20px auto; background: rgba(255,255,255,0.92); 
#         border-radius:14px; box-shadow:0 14px 40px rgba(18,35,60,0.06);
#     }
#     .bubble { padding:12px 14px; border-radius:14px; margin-bottom:12px; max-width:76%; }
#     .bot { background: #f8fafc; margin-right:auto; }
#     .user { background: linear-gradient(90deg,#7aa9ff,#b48aff); color:#fff; margin-left:auto; }
# </style>
# """, unsafe_allow_html=True)

# # ---------------------------
# # Backend Functions (unchanged)
# # ---------------------------
# def login_user(username: str, password: str):
#     try:
#         r = requests.get(f"{API_URL}/login", auth=(username, password), timeout=8)
#         return r.json() if r.status_code == 200 else {"error": "Invalid credentials"}
#     except Exception as e:
#         return {"error": f"Connection error: {e}"}

# def send_message(username: str, password: str, message: str):
#     try:
#         r = requests.post(f"{API_URL}/chat", auth=(username, password), json={"message": message}, timeout=30)
#         return r.json() if r.status_code == 200 else {"error": "Service unavailable"}
#     except Exception as e:
#         return {"error": f"Connection error: {e}"}

# # ---------------------------
# # Session State
# # ---------------------------
# if 'logged_in' not in st.session_state:
#     st.session_state.update({
#         'logged_in': False, 'username': '', 'password': '', 
#         'role': '', 'chat_history': []
#     })

# # ---------------------------
# # Login Screen
# # ---------------------------
# if not st.session_state.logged_in:
#     left, right = st.columns([1.05, 0.95], gap="large")
    
#     with left:
#         try:
#             st.image("chatbot.png", use_column_width=True)
#         except:
#             st.markdown("""
#                 <div style="text-align:center; padding:2rem;">
#                     <div style="font-size:4rem">🤖</div>
#                     <h3 style="color:#13314a;">FinSolve AI</h3>
#                     <p style="color:#475569;">Enterprise Document Intelligence</p>
#                 </div>
#             """, unsafe_allow_html=True)
    
#     with right:
#         with st.container():
#             st.markdown("### 🔐 Secure Login")
#             st.markdown("**Enterprise-Grade Document Intelligence**")
            
#             with st.form("login_form"):
#                 user = st.text_input("👤 Username", placeholder="Corporate ID")
#                 pwd = st.text_input("🔒 Password", type="password", placeholder="Password")
                
#                 if st.form_submit_button("🚀 Login to Dashboard"):
#                     if user and pwd:
#                         with st.spinner("Authenticating..."):
#                             res = login_user(user, pwd)
#                         if "error" not in res:
#                             st.session_state.update({
#                                 'logged_in': True, 'username': user, 'password': pwd,
#                                 'role': res.get("role", "employee"), 'chat_history': []
#                             })
#                             st.rerun()
#                         else:
#                             st.error(res["error"])
#                     else:
#                         st.error("Please enter both fields")

# # ---------------------------
# # Chat Interface
# # ---------------------------
# else:
#     # Sidebar
#     with st.sidebar:
#         st.info(f"**User:** {st.session_state.username}\n\n**Role:** {st.session_state.role}")
#         if st.button("🗑️ Clear Chat", use_container_width=True):
#             st.session_state.chat_history = []
#             st.rerun()
#         if st.button("🚪 Logout", use_container_width=True):
#             for key in ['logged_in', 'username', 'password', 'role', 'chat_history']:
#                 st.session_state[key] = False if key == 'logged_in' else "" if key != 'chat_history' else []
#             st.rerun()
    
#     # Main Chat
#     st.markdown("### 🤖 FinSolve AI Assistant")
#     st.markdown(f"**Enterprise Document Intelligence • {st.session_state.username}**")
    
#     # Messages
#     for msg in st.session_state.chat_history:
#         if msg["type"] == "user":
#             st.markdown(f'<div class="bubble user"><strong>You:</strong> {msg["message"]}</div>', unsafe_allow_html=True)
#         else:
#             st.markdown(f'<div class="bubble bot"><strong>AI:</strong> {msg["message"]}</div>', unsafe_allow_html=True)
    
#     # Input
#     col1, col2 = st.columns([5, 1])
#     with col1:
#         user_input = st.text_input("💭 Your message...", label_visibility="collapsed")
#     with col2:
#         if st.button("Send", use_container_width=True) and user_input.strip():
#             st.session_state.chat_history.append({
#                 "type": "user", "message": user_input.strip(), "timestamp": datetime.now()
#             })
            
#             with st.spinner("Thinking..."):
#                 res = send_message(st.session_state.username, st.session_state.password, user_input.strip())
            
#             if "error" not in res:
#                 st.session_state.chat_history.append({
#                     "type": "bot", "message": res.get("answer", "No response."),
#                     "sources": res.get("sources", []), "timestamp": datetime.now()
#                 })
#             st.rerun()

# # Footer
# st.markdown("---")
# st.markdown("<div style='text-align:center; color:#64748b;'><small>FinSolve AI • Secure Enterprise Platform</small></div>", unsafe_allow_html=True)

#-----------------------------------------------------------------------------
# # app.py
# """
# FinSolve AI Assistant
# Light pastel gradient background with enhanced visibility for all elements
# Features preserved: login, chat, sidebar (clear/logout), chat history, sources
# """
# import streamlit as st
# import requests
# from datetime import datetime
# import os

# API_URL = "http://127.0.0.1:8000"
# st.set_page_config(page_title="FinSolve AI Assistant", layout="wide", page_icon="🤖", initial_sidebar_state="collapsed")

# # ---------------------------
# # Updated CSS: remove solid white bars, sidebar matches theme (only CSS changed)
# # ---------------------------
# st.markdown("""
# <style>
# /* ===== Remove Streamlit's top black/white bar ===== */
# header[data-testid="stHeader"] {display: none !important;}
# div[data-testid="stToolbar"] {display: none !important;}

# /* ===== Global Theme ===== */
# :root {
#     --text: #1e293b;
#     --muted: #334155;
#     --accent1: #4f7df9;
#     --accent2: #8b5cf6;
#     --card-bg: rgba(255,255,255,0.78);
#     --input-bg: rgba(255,255,255,0.68);
#     --glass-border: rgba(255,255,255,0.4);
# }

# .stApp {
#     background: linear-gradient(135deg, #cfefff 0%, #e6ddff 50%, #f4f1ff 100%);
#     background-attachment: fixed;
#     background-size: cover;
#     color: var(--text);
#     font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', Roboto, Arial;
# }

# /* ===== Sidebar ===== */
# section[data-testid="stSidebar"] {
#     background: linear-gradient(180deg, rgba(245,247,255,0.85), rgba(230,230,255,0.75)) !important;
#     border-right: 1px solid rgba(200,200,255,0.3);
#     backdrop-filter: blur(20px);
# }
# section[data-testid="stSidebar"] * {
#     color: var(--text) !important;
#     font-weight: 500 !important;
# }
# section[data-testid="stSidebar"] h2, 
# section[data-testid="stSidebar"] h3 {
#     color: var(--accent2) !important;
#     font-weight: 700 !important;
# }
# section[data-testid="stSidebar"] .stButton>button {
#     background: linear-gradient(90deg, var(--accent1), var(--accent2)) !important;
#     color: #fff !important;
#     font-weight: 600 !important;
#     border: none !important;
#     border-radius: 10px !important;
# }

# /* ===== Login Card ===== */
# .login-card {
#     background: var(--card-bg);
#     border-radius: 16px;
#     padding: 32px;
#     border: 1px solid var(--glass-border);
#     box-shadow: 0 18px 40px rgba(0,0,0,0.08);
# }
# .login-title {
#     font-size: 24px;
#     font-weight: 700;
#     color: var(--text);
# }
# .login-sub {
#     font-size: 15px;
#     color: var(--muted);
#     margin-bottom: 20px;
# }

# /* ===== Input Fields ===== */
# .stTextInput>div>div>input, 
# .stTextArea>div>div>textarea {
#     border-radius: 10px !important;
#     border: 1px solid rgba(180,190,255,0.4) !important;
#     background: var(--input-bg) !important;
#     color: var(--text) !important;
# }
# .stTextInput>div>div>input:focus,
# .stTextArea>div>div>textarea:focus {
#     border-color: var(--accent1) !important;
#     box-shadow: 0 0 0 3px rgba(79,125,249,0.15) !important;
# }
# /* ===== Make Username and Password labels bold, larger, and black ===== */
# div[data-testid="stTextInput"] label p {
#     font-size: 1.4rem !important;      /* larger text */
#     font-weight: 800 !important;       /* bolder font */
#     color: #000000 !important;         /* pure black */
#     margin-bottom: 0.4rem !important;
#     letter-spacing: 0.3px !important;
# }

            

# /* ===== Buttons ===== */
# .stButton>button {
#     background: linear-gradient(90deg, var(--accent1), var(--accent2)) !important;
#     color: white !important;
#     border-radius: 10px !important;
#     font-weight: 600 !important;
#     border: none !important;
#     padding: 10px 20px !important;
#     box-shadow: 0 8px 24px rgba(79,125,249,0.25);
# }
# .stButton>button:hover {
#     transform: translateY(-2px);
#     box-shadow: 0 12px 30px rgba(79,125,249,0.35);
# }

# /* ===== Chat Bubbles ===== */
# .user-message {
#     background: linear-gradient(135deg, var(--accent1), var(--accent2));
#     color: white;
# }
# .bot-message {
#     background: rgba(255,255,255,0.9);
#     color: var(--text);
# }

# /* ===== Footer ===== */
# .footer {
#     text-align: center;
#     color: var(--muted);
#     margin-top: 2rem;
#     font-size: 14px;
# }
#             /* ===== Dark style text area ===== */
# .stTextArea > div > div > textarea {
#     background-color: #0f172a !important;  /* dark navy box */
#     color: #ffffff !important;             /* white text */
#     border: 1px solid #334155 !important;
# }

# /* ===== Increase size of section headers and labels ===== */

# /* Chat Section Header (💬 Document Intelligence Chat) */
# .sub-header {
#     font-size: 1.9rem !important;      /* previously 1.5rem */
#     font-weight: 800 !important;
#     color: #1e293b !important;         /* dark navy */
#     margin-bottom: 1.5rem !important;
#     text-shadow: 0 1px 2px rgba(0,0,0,0.05);
# }

# /* ===== Text Area Label (💭 Ask about your documents:) ===== */
# div[data-testid="stTextArea"] label p {
#     font-size: 1.8rem !important;       /* bigger, readable */
#     font-weight: 800 !important;        /* bold and clean */
#     color: #1e293b !important;          /* elegant dark navy tone */
#     margin-bottom: 0.6rem !important;
#     letter-spacing: 0.4px !important;
#     text-shadow: 0 1px 2px rgba(0,0,0,0.08);
# }



# </style>
# """, unsafe_allow_html=True)

# # ---------------------------
# # Helper functions
# # ---------------------------
# def login_user(username: str, password: str):
#     try:
#         r = requests.get(f"{API_URL}/login", auth=(username, password), timeout=8)
#         return r.json() if r.status_code == 200 else {"error": f"Login failed: {r.status_code}"}
#     except Exception as e:
#         return {"error": f"Connection error: {e}"}

# def send_message(username: str, password: str, message: str):
#     try:
#         r = requests.post(f"{API_URL}/chat", auth=(username, password), json={"message": message}, timeout=30)
#         return r.json() if r.status_code == 200 else {"error": f"Chat failed: {r.status_code}"}
#     except Exception as e:
#         return {"error": f"Connection error: {e}"}

# # ---------------------------
# # Session defaults
# # ---------------------------
# defaults = {"logged_in": False, "username": "", "password": "", "role": "", "chat_history": []}
# for k, v in defaults.items():
#     if k not in st.session_state:
#         st.session_state[k] = v

# # ---------------------------
# # LOGIN SCREEN
# # ---------------------------
# if not st.session_state.logged_in:
#     left_col, right_col = st.columns([1.05, 0.95], gap="large")

#     # LEFT: image panel
#     with left_col:
#         st.markdown('<div class="left-panel">', unsafe_allow_html=True)
#         img_path = "chatbot.png"
#         if os.path.exists(img_path):
#             st.image(img_path, use_column_width=False, width=480)
#         else:
#             st.markdown(
#                 '<div style="text-align:center; padding: 2rem;">'
#                 '<div style="font-size: 80px; margin-bottom: 1rem;">🤖</div>'
#                 '<h2 style="color: #1e293b; margin: 0 0 0.5rem 0;">FinSolve AI</h2>'
#                 '<p style="color: #475569; margin: 0; font-size: 18px;">Enterprise Document Intelligence Platform</p>'
#                 '</div>',
#                 unsafe_allow_html=True,
#             )
#         st.markdown('</div>', unsafe_allow_html=True)

#     # RIGHT: login card
#     with right_col:
#         st.markdown('<div class="right-panel">', unsafe_allow_html=True)
#         st.markdown('<div class="login-card">', unsafe_allow_html=True)

#         st.markdown('<div class="login-title">🔐 Secure Login</div>', unsafe_allow_html=True)
#         st.markdown('<div class="login-sub">Enterprise-Grade Document Intelligence Platform</div>', unsafe_allow_html=True)

#         with st.form("login_form"):
#             username = st.text_input(
#                 "👤 Username",
#                 placeholder="Enter your corporate username",
#                 key="username_input"
#             )
#             password = st.text_input(
#                 "🔒 Password",
#                 type="password",
#                 placeholder="Enter your password",
#                 key="password_input"
#             )
#             submitted = st.form_submit_button("🚀 Login to Dashboard", use_container_width=True)

#             if submitted:
#                 if not username or not password:
#                     st.error("❌ Please provide both username and password.")
#                 else:
#                     with st.spinner("🔐 Authenticating..."):
#                         res = login_user(username, password)
#                     if "error" in res:
#                         st.error(f"❌ {res['error']}")
#                     else:
#                         st.session_state.logged_in = True
#                         st.session_state.username = username
#                         st.session_state.password = password
#                         st.session_state.role = res.get("role", "employee")
#                         st.session_state.chat_history = []
#                         st.success(f"🎉 Welcome back, {username}!")
#                         st.rerun()

#         st.markdown('</div></div>', unsafe_allow_html=True)

# # ---------------------------
# # MAIN CHAT UI (after login)
# # ---------------------------
# else:
#     # Sidebar with user info
#     with st.sidebar:
#         st.markdown('<div class="user-card">', unsafe_allow_html=True)
#         st.subheader("👤 User Information")
#         st.write(f"**Username:** {st.session_state.username}")
#         st.write(f"**Role:** {st.session_state.role}")
#         st.markdown('</div>', unsafe_allow_html=True)

#         if st.button("🚪 Sign Out", use_container_width=True):
#             st.session_state.logged_in = False
#             st.session_state.username = ""
#             st.session_state.password = ""
#             st.session_state.role = ""
#             st.session_state.chat_history = []
#             st.rerun()

#     # Main chat area
#     col1, col2 = st.columns([3, 1])
#     with col1:
#         st.markdown('<div class="sub-header">💬 Document Intelligence Chat</div>', unsafe_allow_html=True)
#     with col2:
#         if st.button("🗑️ Clear Chat", use_container_width=True):
#             st.session_state.chat_history = []
#             st.rerun()

#     # Display chat history
#     for chat in st.session_state.chat_history:
#         if chat["type"] == "user":
#             st.markdown(f"""
#             <div class="chat-container user-message">
#                 <strong>👤 You:</strong><br>
#                 {chat["message"]}
#                 <div style="text-align: right; font-size: 0.8rem; color: rgba(47,59,82,0.7); margin-top: 0.5rem;">
#                     {chat["timestamp"].strftime("%H:%M")}
#                 </div>
#             </div>
#             """, unsafe_allow_html=True)
#         else:
#             st.markdown(f"""
#             <div class="chat-container bot-message">
#                 <strong>🤖 FinSolve AI:</strong><br>
#                 {chat["message"]}
#                 <div style="text-align: right; font-size: 0.8rem; color: #64748b; margin-top: 0.5rem;">
#                     {chat["timestamp"].strftime("%H:%M")}
#                 </div>
#             </div>
#             """, unsafe_allow_html=True)

#             if chat.get("sources"):
#                 st.markdown("""
#                 <div class="sources-box">
#                     <strong>📚 Source Documents:</strong><br>
#                 """, unsafe_allow_html=True)
#                 for src in chat["sources"]:
#                     st.markdown(f"• {src}")
#                 st.markdown("</div>", unsafe_allow_html=True)

#     # Chat input
#     st.markdown("---")
#     user_message = st.text_area(
#         "💭 Ask about your documents:",
#         placeholder="Type your question here about company documents, data, or policies...",
#         height=120,
#         key="user_input"
#     )

#     col1, col2, col3 = st.columns([3, 1, 1])
#     with col2:
#         send_btn = st.button("Get Answer", use_container_width=True)

#     if send_btn and user_message.strip():
#         # Add user message to chat history
#         st.session_state.chat_history.append({
#             "type": "user",
#             "message": user_message,
#             "timestamp": datetime.now()
#         })

#         # Send to backend
#         with st.spinner("🔍 Analyzing documents and generating response..."):
#             result = send_message(
#                 st.session_state.username,
#                 st.session_state.password,
#                 user_message
#             )

#         if "error" in result:
#             st.error(f"❌ {result['error']}")
#         else:
#             # Add bot response to chat history
#             st.session_state.chat_history.append({
#                 "type": "bot",
#                 "message": result.get("answer", "No response generated."),
#                 "sources": result.get("sources", []),
#                 "timestamp": datetime.now()
#             })
#             st.rerun()

# # Footer
# st.markdown(
#     '<div class="footer">'
#     'Powered by FinSolve AI • Secure Role-Based Access Control • Enterprise Ready'
#     '</div>',
#     unsafe_allow_html=True
# )

#---------------------------------------------------------------------------------
# app.py
"""
FinSolve AI Assistant
Light pastel gradient background with enhanced visibility for all elements
Features preserved: login, chat, sidebar (clear/logout), chat history, sources
Minimal updates: safe_rerun(), selected_files support sent to backend.
"""
import streamlit as st
import requests
from datetime import datetime
import os
import uuid
from pathlib import Path

# Import role helpers (used only to compute available files for sidebar)
from app.role_manager import BASE_DATA_PATH, get_allowed_folders

API_URL = "http://127.0.0.1:8000"
st.set_page_config(page_title="FinSolve AI Assistant", layout="wide", page_icon="🤖", initial_sidebar_state="collapsed")

# ---------------------------
# Updated CSS: remove solid white bars, sidebar matches theme (only CSS changed)
# (kept from your original; added a tiny rule to ensure password text is visible)
# ---------------------------
st.markdown("""
<style>
/* ===== Remove Streamlit's top black/white bar ===== */
header[data-testid="stHeader"] {display: none !important;}
div[data-testid="stToolbar"] {display: none !important;}

/* ===== Global Theme ===== */
:root {
    --text: #1e293b;
    --muted: #334155;
    --accent1: #4f7df9;
    --accent2: #8b5cf6;
    --card-bg: rgba(255,255,255,0.78);
    --input-bg: rgba(255,255,255,0.68);
    --glass-border: rgba(255,255,255,0.4);
}

.stApp {
    background: linear-gradient(135deg, #cfefff 0%, #e6ddff 50%, #f4f1ff 100%);
    background-attachment: fixed;
    background-size: cover;
    color: var(--text);
    font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', Roboto, Arial;
}

/* ===== Sidebar ===== */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, rgba(245,247,255,0.85), rgba(230,230,255,0.75)) !important;
    border-right: 1px solid rgba(200,200,255,0.3);
    backdrop-filter: blur(20px);
}
section[data-testid="stSidebar"] * {
    color: var(--text) !important;
    font-weight: 500 !important;
}
section[data-testid="stSidebar"] h2, 
section[data-testid="stSidebar"] h3 {
    color: var(--accent2) !important;
    font-weight: 700 !important;
}
section[data-testid="stSidebar"] .stButton>button {
    background: linear-gradient(90deg, var(--accent1), var(--accent2)) !important;
    color: #fff !important;
    font-weight: 600 !important;
    border: none !important;
    border-radius: 10px !important;
}

/* ===== Login Card ===== */
.login-card {
    background: var(--card-bg);
    border-radius: 16px;
    padding: 32px;
    border: 1px solid var(--glass-border);
    box-shadow: 0 18px 40px rgba(0,0,0,0.08);
}
.login-title {
    font-size: 24px;
    font-weight: 700;
    color: var(--text);
}
.login-sub {
    font-size: 15px;
    color: var(--muted);
    margin-bottom: 20px;
}

/* ===== Input Fields ===== */
.stTextInput>div>div>input, 
.stTextArea>div>div>textarea {
    border-radius: 10px !important;
    border: 1px solid rgba(180,190,255,0.4) !important;
    background: var(--input-bg) !important;
    color: var(--text) !important;
}
.stTextInput>div>div>input:focus,
.stTextArea>div>div>textarea:focus {
    border-color: var(--accent1) !important;
    box-shadow: 0 0 0 3px rgba(79,125,249,0.15) !important;
}
/* ===== Make Username and Password labels bold, larger, and black ===== */
div[data-testid="stTextInput"] label p {
    font-size: 1.4rem !important;      /* larger text */
    font-weight: 800 !important;       /* bolder font */
    color: #000000 !important;         /* pure black */
    margin-bottom: 0.4rem !important;
    letter-spacing: 0.3px !important;
}

/* Ensure password input text is visible (black) and background light */
input[type="password"] {
    color: #000000 !important;
    background: rgba(255,255,255,0.95) !important;
}

/* ===== Buttons ===== */
.stButton>button {
    background: linear-gradient(90deg, var(--accent1), var(--accent2)) !important;
    color: white !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    border: none !important;
    padding: 10px 20px !important;
    box-shadow: 0 8px 24px rgba(79,125,249,0.25);
}
.stButton>button:hover {
    transform: translateY(-2px);
    box-shadow: 0 12px 30px rgba(79,125,249,0.35);
}

/* ===== Chat Bubbles ===== */
.user-message {
    background: linear-gradient(135deg, var(--accent1), var(--accent2));
    color: white;
}
.bot-message {
    background: rgba(255,255,255,0.9);
    color: var(--text);
}

/* ===== Footer ===== */
.footer {
    text-align: center;
    color: var(--muted);
    margin-top: 2rem;
    font-size: 14px;
}
            /* ===== Dark style text area ===== */
.stTextArea > div > div > textarea {
    background-color: #0f172a !important;  /* dark navy box */
    color: #ffffff !important;             /* white text */
    border: 1px solid #334155 !important;
}

/* ===== Increase size of section headers and labels ===== */

/* Chat Section Header (💬 Document Intelligence Chat) */
.sub-header {
    font-size: 1.9rem !important;      /* previously 1.5rem */
    font-weight: 800 !important;
    color: #1e293b !important;         /* dark navy */
    margin-bottom: 1.5rem !important;
    text-shadow: 0 1px 2px rgba(0,0,0,0.05);
}

/* ===== Text Area Label (💭 Ask about your documents:) ===== */
div[data-testid="stTextArea"] label p {
    font-size: 1.8rem !important;       /* bigger, readable */
    font-weight: 800 !important;        /* bold and clean */
    color: #1e293b !important;          /* elegant dark navy tone */
    margin-bottom: 0.6rem !important;
    letter-spacing: 0.4px !important;
    text-shadow: 0 1px 2px rgba(0,0,0,0.08);
}

/* ===== Black success message ===== */
.black-success {
    color: #000000 !important;
    font-weight: 600 !important;
    font-size: 1.1rem !important;
}
            /* ===== Admin header same size as other headers ===== */
.admin-header {
    color: #000000 !important;
    font-weight: 700 !important;
    font-size: 1.9rem !important;
    margin-bottom: 1.5rem !important;
}
</style>
""", unsafe_allow_html=True)

# ---------------------------
# Simple rerun function (FIXED - no double click)
# ---------------------------
def safe_rerun():
    """Simple reliable rerun"""
    st.rerun()

# ---------------------------
# Helper functions (kept same but extended send_message to accept selected_files)
# ---------------------------
def login_user(username: str, password: str):
    try:
        r = requests.get(f"{API_URL}/login", auth=(username, password), timeout=8)
        return r.json() if r.status_code == 200 else {"error": f"Login failed: {r.status_code}"}
    except Exception as e:
        return {"error": f"Connection error: {e}"}

def send_message(username: str, password: str, message: str, selected_files=None):
    """
    Sends the chat request to backend. If selected_files is provided (list of dept/filename),
    it will be included in the JSON payload as `selected_files`.
    """
    try:
        payload = {"message": message}
        if selected_files:
            payload["selected_files"] = selected_files
        r = requests.post(f"{API_URL}/chat", auth=(username, password), json=payload, timeout=30)
        return r.json() if r.status_code == 200 else {"error": f"Chat failed: {r.status_code}"}
    except Exception as e:
        return {"error": f"Connection error: {e}"}

# ---------------------------
# Session defaults
# ---------------------------
defaults = {"logged_in": False, "username": "", "password": "", "role": "", "chat_history": [], "selected_files": []}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ---------------------------
# LOGIN SCREEN
# ---------------------------
if not st.session_state.logged_in:
    left_col, right_col = st.columns([1.05, 0.95], gap="large")

    # LEFT: image panel
    with left_col:
        st.markdown('<div class="left-panel">', unsafe_allow_html=True)
        img_path = "chatbot.png"
        if os.path.exists(img_path):
            st.image(img_path, use_column_width=False, width=480)
        else:
            st.markdown(
                '<div style="text-align:center; padding: 2rem;">'
                '<div style="font-size: 80px; margin-bottom: 1rem;">🤖</div>'
                '<h2 style="color: #1e293b; margin: 0 0 0.5rem 0;">FinSolve AI</h2>'
                '<p style="color: #475569; margin: 0; font-size: 18px;">Enterprise Document Intelligence Platform</p>'
                '</div>',
                unsafe_allow_html=True,
            )
        st.markdown('</div>', unsafe_allow_html=True)

    # RIGHT: login card
    with right_col:
        st.markdown('<div class="right-panel">', unsafe_allow_html=True)
        st.markdown('<div class="login-card">', unsafe_allow_html=True)

        st.markdown('<div class="login-title">🔐 Secure Login</div>', unsafe_allow_html=True)
        st.markdown('<div class="login-sub">Enterprise-Grade Document Intelligence Platform</div>', unsafe_allow_html=True)

        with st.form("login_form"):
            username = st.text_input(
                "👤 Username",
                placeholder="Enter your corporate username",
                key="username_input"
            )
            password = st.text_input(
                "🔒 Password",
                type="password",
                placeholder="Enter your password",
                key="password_input"
            )
            submitted = st.form_submit_button("🚀 Login to Dashboard", use_container_width=True)

            if submitted:
                if not username or not password:
                    st.error("❌ Please provide both username and password.")
                else:
                    with st.spinner("🔐 Authenticating..."):
                        res = login_user(username, password)
                    if "error" in res:
                        st.error(f"❌ {res['error']}")
                    else:
                        st.session_state.logged_in = True
                        st.session_state.username = username
                        st.session_state.password = password
                        st.session_state.role = res.get("role", "employee")
                        st.session_state.chat_history = []
                        # Show black success message and redirect immediately
                        st.markdown(f'<div class="black-success">🎉 Welcome back, {username}! Redirecting to 💬 Document Intelligence Chat...</div>', unsafe_allow_html=True)
                        st.rerun()

        st.markdown('</div></div>', unsafe_allow_html=True)

# ---------------------------
# MAIN CHAT UI (after login) - WITH ADMIN FEATURES ADDED
# ---------------------------
else:
    # Sidebar with user info and file selection (minimal addition)
    with st.sidebar:
        st.markdown('<div class="user-card">', unsafe_allow_html=True)
        st.subheader("👤 User Information")
        st.write(f"**Username:** {st.session_state.username}")
        st.write(f"**Role:** {st.session_state.role}")
        st.markdown('</div>', unsafe_allow_html=True)

        # Minimal: list files from allowed folders and allow user to select 0..N files
        st.markdown("---")
        st.markdown("### Available documents")
        # compute base path and allowed folders from role
        try:
            allowed_folders = get_allowed_folders(st.session_state.role)
            # flatten files under allowed folders (common types)
            files = []
            for p in allowed_folders:
                pth = Path(p)
                if pth.exists() and pth.is_dir():
                    for f in pth.rglob("*"):
                        if f.is_file() and f.suffix.lower() in (".md", ".txt", ".csv", ".pdf"):
                            # relative path for sending to backend: folder/file.ext
                            try:
                                rel = f.relative_to(Path(BASE_DATA_PATH))
                                files.append(str(rel.as_posix()))
                            except Exception:
                                # fallback to name only
                                files.append(f.name)
        except Exception:
            files = []

        if files:
            # show files as bullet list (grouping not required to keep minimal)
            for fn in files:
                st.write(f"- {fn}")
        else:
            st.write("_no files found_")

        st.markdown("---")
        st.markdown("### 🔎 Target files for this question (optional)")
        chosen = st.multiselect("Select files to search (leave empty to search all allowed folders)", options=files, default=st.session_state.selected_files)
        st.session_state.selected_files = chosen

        if st.button("🚪 Sign Out", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.session_state.password = ""
            st.session_state.role = ""
            st.session_state.chat_history = []
            st.session_state.selected_files = []
            st.rerun()

    # TOP AREA: header + optional admin button for C-LEVEL (YOUR REQUESTED CODE)
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown('<div class="sub-header">💬 Document Intelligence Chat</div>', unsafe_allow_html=True)

    # Show Admin button in the top-right area (only if logged-in user is C_LEVEL)
    with col2:
        # ensure session flag exists
        if "show_admin_button" not in st.session_state:
            st.session_state.show_admin_button = True if st.session_state.role.lower() == "c_level" else False
        # display the button only for c_level
        if st.session_state.show_admin_button and st.session_state.role.lower() == "c_level":
            if st.button("Admin (C-Level)", use_container_width=True):
                # toggle admin view on button click
                st.session_state.show_admin_view = True
                st.rerun()

    # If admin view is active and user is c_level -> show admin form in main area
    if st.session_state.get("show_admin_view") and st.session_state.role.lower() == "c_level":
        st.markdown('<div style="padding:14px;border-radius:10px;background:rgba(255,255,255,0.92);">', unsafe_allow_html=True)
        st.markdown('<div class="admin-header">🔧 Admin — Create User (C-Level)</div>', unsafe_allow_html=True)
        with st.form("admin_create_user"):
            new_uname = st.text_input("New username (no spaces)", key="admin_new_username")
            new_pwd = st.text_input("New password", type="password", key="admin_new_password")
            role_choice = st.selectbox("Assign Role", ["employee", "hr", "finance", "marketing", "engineering", "c_level"], index=0)
            submit_admin = st.form_submit_button("Create user")
            if submit_admin:
                admin_user = st.session_state.username
                admin_pass = st.session_state.password
                if not new_uname or not new_pwd:
                    st.error("Please provide username and password for the new user.")
                else:
                    try:
                        # FIXED: Use JSON payload and correct endpoint
                        payload = {
                            "username": new_uname.strip().lower(),
                            "password": new_pwd,
                            "role": role_choice
                        }
                        r = requests.post(
                            f"{API_URL}/users", 
                            json=payload,
                            auth=(admin_user, admin_pass), 
                            timeout=10
                        )
                        if r.status_code == 200:
                            st.success(f"✅ Created user '{new_uname.strip().lower()}' with role '{role_choice}'.")
                        else:
                            st.error(f"❌ Backend error: {r.status_code} — {r.text}")
                    except Exception as e:
                        st.error(f"❌ Connection error: {e}")
        st.markdown('</div>', unsafe_allow_html=True)

        # "Back to Chat" control
        if st.button("← Back to Chat", use_container_width=False):
            st.session_state.show_admin_view = False
            st.rerun()

    else:
        # ===== continue with your existing chat UI (unchanged) =====
        
        # Clear chat button
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()

        # display chat history
        for chat in st.session_state.chat_history:
            if chat["type"] == "user":
                st.markdown(f"""
                <div class="chat-container user-message">
                    <strong>👤 You:</strong><br>
                    {chat["message"]}
                    <div style="text-align: right; font-size: 0.8rem; color: rgba(47,59,82,0.7); margin-top: 0.5rem;">
                        {chat["timestamp"].strftime("%H:%M")}
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="chat-container bot-message">
                    <strong>🤖 FinSolve AI:</strong><br>
                    {chat["message"]}
                    <div style="text-align: right; font-size: 0.8rem; color: #64748b; margin-top: 0.5rem;">
                        {chat["timestamp"].strftime("%H:%M")}
                    </div>
                </div>
                """, unsafe_allow_html=True)

                if chat.get("sources"):
                    st.markdown("""
                    <div class="sources-box">
                        <strong>📚 Source Documents:</strong><br>
                    """, unsafe_allow_html=True)
                    for src in chat["sources"]:
                        st.markdown(f"• {src}")
                    st.markdown("</div>", unsafe_allow_html=True)

        # chat input
        st.markdown("---")
        user_message = st.text_area(
            "💭 Ask about your documents:",
            placeholder="Type your question here about company documents, data, or policies...",
            height=120,
            key="user_input"
        )

        col1, col2, col3 = st.columns([3, 1, 1])
        with col2:
            send_btn = st.button("Get Answer", use_container_width=True)

        if send_btn and user_message.strip():
            # Add user message to chat history
            st.session_state.chat_history.append({
                "type": "user",
                "message": user_message,
                "timestamp": datetime.now()
            })

            # Send to backend, include selected_files if any
            with st.spinner("🔍 Analyzing documents and generating response..."):
                sel = st.session_state.selected_files if st.session_state.selected_files else None
                result = send_message(
                    st.session_state.username,
                    st.session_state.password,
                    user_message,
                    selected_files=sel
                )

            if "error" in result:
                st.error(f"❌ {result['error']}")
            else:
                # Add bot response to chat history
                st.session_state.chat_history.append({
                    "type": "bot",
                    "message": result.get("answer", "No response generated."),
                    "sources": result.get("sources", []),
                    "timestamp": datetime.now()
                })
                st.rerun()

# Footer
st.markdown(
    '<div class="footer">'
    'Powered by FinSolve AI • Secure Role-Based Access Control • Enterprise Ready'
    '</div>',
    unsafe_allow_html=True
)