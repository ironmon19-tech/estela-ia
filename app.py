import streamlit as st
import sqlite3
import uuid
import os
import json
import requests
from datetime import datetime

st.set_page_config(page_title="STELLA // NEXUS", page_icon="◆", layout="wide")

PASSWORD = "jojo3389"
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")
DB = "stella.db"

THEMES = {
    "Neon cyan": ("#77f7ff", "#07171d", "#17323a"),
    "Ambar": ("#ffc65a", "#1a1004", "#3a2b12"),
    "Magenta": ("#ff72ca", "#170711", "#3a1730"),
    "Verde": ("#86ff9d", "#07180b", "#19351f"),
}


def db():
    return sqlite3.connect(DB, check_same_thread=False)


def init_db():
    con = db()
    con.execute("CREATE TABLE IF NOT EXISTS conversations (id TEXT PRIMARY KEY, title TEXT, created_at TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY AUTOINCREMENT, conversation_id TEXT, role TEXT, content TEXT, created_at TEXT)")
    con.commit()
    con.close()


init_db()

with st.sidebar:
    st.markdown("### ◆ STELLA")
    st.caption("NEXUS PERSONAL TERMINAL")

    if st.button("＋ NUEVO CHAT", use_container_width=True):
        new_id = str(uuid.uuid4())
        con = db()
        con.execute("INSERT INTO conversations VALUES (?, ?, ?)", (new_id, "Nueva conversación", datetime.now().isoformat()))
        con.commit()
        con.close()
        st.session_state.conversation_id = new_id
        st.rerun()

    st.divider()
    st.caption("CONVERSACIONES")
    con = db()
    chats = con.execute("SELECT id, title FROM conversations ORDER BY created_at DESC").fetchall()
    con.close()

    for chat_id, title in chats:
        col1, col2 = st.columns([5, 1])
        with col1:
            if st.button(title, key=f"chat_{chat_id}", use_container_width=True):
                st.session_state.conversation_id = chat_id
                st.rerun()
        with col2:
            if st.button("×", key=f"del_{chat_id}"):
                con = db()
                con.execute("DELETE FROM messages WHERE conversation_id=?", (chat_id,))
                con.execute("DELETE FROM conversations WHERE id=?", (chat_id,))
                con.commit()
                con.close()
                st.session_state.pop("conversation_id", None)
                st.rerun()

    st.divider()
    theme_name = st.selectbox("ESQUEMA", list(THEMES), key="theme_name")

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.markdown("<div class='boot'>STELLA // NEXUS<br><span>IDENTIFICACIÓN REQUERIDA</span></div>", unsafe_allow_html=True)
    code = st.text_input("Código de acceso", type="password")
    if st.button("INICIAR SESIÓN"):
        if code == PASSWORD:
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("ACCESO DENEGADO")
    st.stop()

accent, background, panel = THEMES[st.session_state.get("theme_name", "Neon cyan")]

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&display=swap');
html, body, [class*="css"] {{ font-family: 'Share Tech Mono', monospace; }}
.stApp {{ background: radial-gradient(circle at 50% 30%, {panel} 0, {background} 55%, #020508 100%); }}
[data-testid="stSidebar"] {{ background: {background}; border-right: 1px solid {accent}55; }}
[data-testid="stChatMessage"] {{ background: {panel}cc; border: 1px solid {accent}33; border-radius: 4px; }}
[data-testid="stTextInput"] input, [data-testid="stChatInput"] textarea {{ border: 1px solid {accent}88 !important; }}
button {{ border: 1px solid {accent}66 !important; color: {accent} !important; }}
h1, h2, h3, p, span, label {{ color: {accent}; }}
.boot {{ text-align: center; margin: 28vh auto 24px; font-size: 28px; letter-spacing: 6px; }}
.boot span {{ font-size: 12px; opacity: .7; }}
</style>
""", unsafe_allow_html=True)

if "conversation_id" not in st.session_state:
    con = db()
    chat = con.execute("SELECT id FROM conversations ORDER BY created_at DESC LIMIT 1").fetchone()
    con.close()
    if chat:
        st.session_state.conversation_id = chat[0]
    else:
        chat_id = str(uuid.uuid4())
        con = db()
        con.execute("INSERT INTO conversations VALUES (?, ?, ?)", (chat_id, "Nueva conversación", datetime.now().isoformat()))
        con.commit()
        con.close()
        st.session_state.conversation_id = chat_id

conversation_id = st.session_state.conversation_id

st.markdown("## ◆ STELLA // TERMINAL")
st.caption("MEMORIA PERSISTENTE · OLLAMA LOCAL · SIN NUBE EXTERNA")

con = db()
rows = con.execute("SELECT role, content FROM messages WHERE conversation_id=? ORDER BY id", (conversation_id,)).fetchall()
con.close()

for role, content in rows:
    with st.chat_message(role):
        st.markdown(content)


def ollama_reply(history):
    payload = {
        "model": OLLAMA_MODEL,
        "messages": [{"role": "system", "content": "Eres Stella, una asistente personal clara, discreta y educada. Responde en español."}] + history,
        "stream": False,
    }
    response = requests.post(f"{OLLAMA_URL}/api/chat", json=payload, timeout=120)
    response.raise_for_status()
    return response.json()["message"]["content"]


prompt = st.chat_input("Transmite una instrucción...")
if prompt:
    con = db()
    count = con.execute("SELECT COUNT(*) FROM messages WHERE conversation_id=?", (conversation_id,)).fetchone()[0]
    if count == 0:
        title = prompt[:36] + ("…" if len(prompt) > 36 else "")
        con.execute("UPDATE conversations SET title=? WHERE id=?", (title, conversation_id))
    con.execute("INSERT INTO messages(conversation_id, role, content, created_at) VALUES (?, ?, ?, ?)", (conversation_id, "user", prompt, datetime.now().isoformat()))
    con.commit()
    con.close()

    with st.chat_message("user"):
        st.markdown(prompt)

    history = [{"role": r, "content": c} for r, c in rows] + [{"role": "user", "content": prompt}]

    with st.chat_message("assistant"):
        try:
            reply = ollama_reply(history)
        except requests.exceptions.RequestException:
            reply = "⚠ OLLAMA NO RESPONDE. Inicia Ollama y el modelo configurado, por ejemplo: `ollama run llama3.2`."
        st.markdown(reply)

    con = db()
    con.execute("INSERT INTO messages(conversation_id, role, content, created_at) VALUES (?, ?, ?, ?)", (conversation_id, "assistant", reply, datetime.now().isoformat()))
    con.commit()
    con.close()
