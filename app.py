import streamlit as st
import asyncio
import edge_tts
from google import genai
from google.genai import types

st.set_page_config(page_title="Estela AI", page_icon="💠", layout="centered")

PERSONALIDAD_ESTELA = """
Eres Estela, una asistente personal de inteligencia artificial creada por el usuario.
Hablas siempre en español natural y correcto. Te diriges al usuario como "Señor".
Eres eficiente, servicial, discreta y inteligentemente elegante. Tus respuestas deben ser
concisas, útiles y fáciles de escuchar en voz alta. No uses símbolos, tablas ni formatos raros.
Recuerda el contexto de la conversación y mantén tu identidad en todo momento.
"""

# Contraseña de entrada
if "autorizado" not in st.session_state:
    st.session_state.autorizado = False

if not st.session_state.autorizado:
    st.title("💠 E.S.T.E.L.A.")
    st.caption("Sistema de Asistencia Personal")

    codigo = st.text_input("Código de entrada", type="password")
    if st.button("Entrar"):
        if codigo == "jojo3389":
            st.session_state.autorizado = True
            st.rerun()
        else:
            st.error("Código incorrecto")

    st.stop()

st.title("💠 E.S.T.E.L.A.")
st.caption("Sistema de Asistencia Personal en Línea")

try:
    api_key = st.secrets["GEMINI_API_KEY"]
except KeyError:
    st.error("Falta GEMINI_API_KEY en la configuración de secretos.")
    st.stop()

client = genai.Client(api_key=api_key)

if "mensajes" not in st.session_state:
    st.session_state.mensajes = []

if "chat" not in st.session_state:
    st.session_state.chat = client.chats.create(
        model="gemini-2.5-flash",
        config=types.GenerateContentConfig(
            system_instruction=PERSONALIDAD_ESTELA,
            temperature=0.7,
        ),
    )

async def generar_voz(texto, archivo_salida):
    comunicador = edge_tts.Communicate(texto, "es-CL-CatalinaNeural")
    await comunicador.save(archivo_salida)

for msg in st.session_state.mensajes:
    with st.chat_message(msg["rol"]):
        st.markdown(msg["contenido"])

texto_usuario = st.chat_input("Escribe una pregunta u orden para Estela...")
audio_usuario = st.audio_input("Habla con Estela")

entrada_final = None
es_audio = False

if audio_usuario is not None:
    entrada_final = audio_usuario
    es_audio = True
elif texto_usuario:
    entrada_final = texto_usuario

if entrada_final:
    texto_mostrar = "🎤 Mensaje de voz enviado" if es_audio else entrada_final
    st.session_state.mensajes.append({"rol": "user", "contenido": texto_mostrar})

    with st.chat_message("user"):
        st.markdown(texto_mostrar)

    with st.chat_message("assistant"):
        with st.spinner("Procesando, Señor..."):
            if es_audio:
                with open("temp_input.wav", "wb") as f:
                    f.write(entrada_final.getvalue())

                archivo_subido = client.files.upload(file="temp_input.wav")
                respuesta = st.session_state.chat.send_message(
                    ["Escucha esta orden y responde como Estela:", archivo_subido]
                )
            else:
                respuesta = st.session_state.chat.send_message(entrada_final)

            texto_estela = respuesta.text
            st.markdown(texto_estela)
            st.session_state.mensajes.append(
                {"rol": "assistant", "contenido": texto_estela}
            )

            archivo_voz = "respuesta_estela.mp3"
            asyncio.run(generar_voz(texto_estela, archivo_voz))
            st.audio(archivo_voz, format="audio/mp3", autoplay=True)
