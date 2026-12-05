import streamlit as st
from datetime import datetime

st.set_page_config(page_title="Stella", page_icon="💠", layout="centered")

if "autorizado" not in st.session_state:
    st.session_state.autorizado = False

if not st.session_state.autorizado:
    st.title("💠 Stella")
    st.caption("Sistema de Asistencia Personal")
    codigo = st.text_input("Código de entrada", type="password")
    if st.button("Entrar"):
        if codigo == "jojo3389":
            st.session_state.autorizado = True
            st.rerun()
        else:
            st.error("Código incorrecto")
    st.stop()

st.title("💠 S.T.E.L.L.A.")
st.caption("Asistente local en español · sin Gemini ni OpenAI")

if "mensajes" not in st.session_state:
    st.session_state.mensajes = []

for mensaje in st.session_state.mensajes:
    with st.chat_message(mensaje["rol"]):
        st.markdown(mensaje["contenido"])


def responder(texto):
    consulta = texto.lower().strip()
    if not consulta:
        return "Escriba una orden para Stella."
    if any(p in consulta for p in ("hola", "buenos días", "buenas tardes", "buenas noches")):
        return "Hola. Soy Stella y estoy lista para ayudarle."
    if "como te llamas" in consulta or "cómo te llamas" in consulta or "tu nombre" in consulta:
        return "Soy Stella, su asistente local."
    if "ayuda" in consulta:
        return "Puedo responder algunas preguntas básicas y recordar esta conversación mientras la sesión esté abierta. No uso servicios externos ni genero respuestas con un modelo de lenguaje."
    if "hora" in consulta:
        return f"La hora de este servidor es {datetime.now().strftime('%H:%M')}."
    if "fecha" in consulta:
        return f"La fecha de este servidor es {datetime.now().strftime('%d/%m/%Y')}."
    if "adiós" in consulta or "adios" in consulta or "hasta luego" in consulta:
        return "Hasta pronto. Stella estará aquí cuando vuelva."
    return "Entendido. Este modo local funciona con respuestas básicas programadas; todavía no tengo un modelo de IA conectado, así que no puedo comprender ni contestar cualquier pregunta."

entrada = st.chat_input("Escribe un mensaje para Stella...")
if entrada:
    st.session_state.mensajes.append({"rol": "user", "contenido": entrada})
    with st.chat_message("user"):
        st.markdown(entrada)
    respuesta = responder(entrada)
    with st.chat_message("assistant"):
        st.markdown(respuesta)
    st.session_state.mensajes.append({"rol": "assistant", "contenido": respuesta})
