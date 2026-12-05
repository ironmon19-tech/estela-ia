import streamlit as st

st.set_page_config(page_title="Stella AI", page_icon="💠", layout="centered")

PERSONALIDAD_STELLA = """
Soy Stella, una asistente personal local creada para el Señor.
Soy eficiente, educada, discreta y clara. Respondo en español natural y breve.
"""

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
st.caption("Sistema de Asistencia Personal")

if "mensajes" not in st.session_state:
    st.session_state.mensajes = []

for mensaje in st.session_state.mensajes:
    with st.chat_message(mensaje["rol"]):
        st.markdown(mensaje["contenido"])


def responder(texto):
    consulta = texto.lower().strip()

    if not consulta:
        return "Señor, escriba una orden para Stella."

    if any(palabra in consulta for palabra in ["hola", "buenos días", "buenas tardes", "buenas noches"]):
        return "Hola, Señor. Soy Stella. Estoy lista para ayudarle."

    if "como te llamas" in consulta or "tu nombre" in consulta:
        return "Soy Stella, su asistente personal local."

    if "quien te creo" in consulta or "quién te creó" in consulta:
        return "Fui creada por usted y diseñada para una comunicación clara y eficiente."

    if "ayuda" in consulta:
        return "Puedo mantener una conversación local en español, recordar el historial de esta sesión y ayudarle con órdenes básicas."

    if "hora" in consulta:
        from datetime import datetime
        return f"La hora actual es {datetime.now().strftime('%H:%M')}."

    if "fecha" in consulta:
        from datetime import datetime
        return f"La fecha actual es {datetime.now().strftime('%d de %B de %Y')} ."

    if "adios" in consulta or "hasta luego" in consulta:
        return "Hasta pronto, Señor. Stella permanecerá a su disposición."

    return "Entendido, Señor. Este es el modo local de Stella. Puedo conversar con frases básicas, pero aún no tengo acceso a un modelo externo de lenguaje."


entrada = st.chat_input("Escribe una orden para Stella...")

if entrada:
    st.session_state.mensajes.append({"rol": "user", "contenido": entrada})

    with st.chat_message("user"):
        st.markdown(entrada)

    respuesta = responder(entrada)

    with st.chat_message("assistant"):
        st.markdown(respuesta)

    st.session_state.mensajes.append({"rol": "assistant", "contenido": respuesta})
