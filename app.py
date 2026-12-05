import streamlit as st
import sqlite3
import uuid
import os
import requests
from datetime import datetime
from google import genai
from google.genai import types

st.set_page_config(page_title="STELLA // NEXUS", page_icon="◆", layout="wide")

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
DB = "stella.db"

THEMES = {
    "Neon cyan": ("#77f7ff", "#07171d", "#17323a"),
    "Ambar": ("#ffc65a", "#1a1004", "#3a2b12"),
    "Magenta": ("#ff72ca", "#170711", "#3a1730"),
    "Verde": ("#86ff9d", "#07180b", "#19351f"),
}


def gemini_api_key():
    """Read the API key from Streamlit Secrets or the environment; never display it."""
    try:
        key = st.secrets.get("GEMINI_API_KEY")
    except Exception:
        key = None
    return key or os.getenv("GEMINI_API_KEY")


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
st.caption("MEMORIA PERSISTENTE · GEMINI FLASH")
if not gemini_api_key():
    st.warning("Falta configurar GEMINI_API_KEY en Streamlit Cloud → Settings → Secrets. Guarda la clave allí y reinicia la app.")

con = db()
rows = con.execute("SELECT role, content FROM messages WHERE conversation_id=? ORDER BY id", (conversation_id,)).fetchall()
con.close()

for role, content in rows:
    with st.chat_message(role):
        st.markdown(content)


def gemini_reply(history):
    key = gemini_api_key()
    if not key:
        raise ValueError("missing_api_key")

    client = genai.Client(api_key=key)
    contents = [
        {
            "role": "user" if role == "user" else "model",
            "parts": [{"text": content}],
        }
        for role, content in history
    ]
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction="Eres Stella, una asistente personal clara, discreta y educada. Responde en español."
        ),
    )
    if not response.text:
        raise RuntimeError("Gemini devolvió una respuesta vacía.")
    return response.text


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

    history = rows + [("user", prompt)]

    with st.chat_message("assistant"):
        try:
            reply = gemini_reply(history)
        except ValueError as exc:
            if str(exc) == "missing_api_key":
                reply = "⚠ Falta la clave de Gemini. Añade GEMINI_API_KEY en Streamlit Cloud → Settings → Secrets y reinicia la app."
            else:
                reply = "⚠ No se pudo iniciar la conexión con Gemini."
        except Exception:
            reply = "⚠ No se pudo conectar con Gemini. Comprueba que la clave sea válida y que tengas cuota disponible."
        st.markdown(reply)

    con = db()
    con.execute("INSERT INTO messages(conversation_id, role, content, created_at) VALUES (?, ?, ?, ?)", (conversation_id, "assistant", reply, datetime.now().isoformat()))
    con.commit()
    con.close()
