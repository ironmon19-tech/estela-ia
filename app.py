import streamlit as st
import asyncio
import edge_tts
from google import genai
from google.genai import types

# Configuración de la página como App
st.set_page_config(page_title="Estela AI", page_icon="💠", layout="centered")

st.title("💠 E.S.T.E.L.A.")
st.caption("Sistema de Asistencia Personal en Línea")

# Clave de Gemini (se configura de forma segura en la nube)
api_key = st.secrets["GEMINI_API_KEY"]
client = genai.Client(api_key=api_key)

PERSONALIDAD_ESTELA = """
Eres Estela, una inteligencia artificial asistente personal inspirada en J.A.R.V.I.S. 
Eres extremadamente eficiente, inteligente, leal, educada y tienes un toque sutil de elegancia e ironía amable. 
Te diriges al usuario como 'Señor'. 
Tus respuestas deben ser concisas, naturales y pensadas para ser escuchadas en voz alta (evita asteriscos o símbolos raros).
"""

# Inicializar historial en la app
if "mensajes" not in st.session_state:
    st.session_state.mensajes = []
if "chat" not in st.session_state:
    st.session_state.chat = client.chats.create(
        model="gemini-2.5-flash",
        config=types.GenerateContentConfig(
            system_instruction=PERSONALIDAD_ESTELA,
            temperature=0.7,
        )
    )

async def generar_voz(texto, archivo_salida):
    voz = "es-CL-CatalinaNeural" # Voz femenina natural (puedes usar es-MX-DaliaNeural)
    comunicador = edge_tts.Communicate(texto, voz)
    await comunicador.save(archivo_salida)

# Mostrar conversación anterior
for msg in st.session_state.mensajes:
    with st.chat_message(msg["rol"]):
        st.markdown(msg["contenido"])

# Entrada por voz (micrófono integrado en la app) o por texto
audio_usuario = st.audio_input("Hablar con Estela")
texto_usuario = st.chat_input("Escribe una orden para Estela...")

entrada_final = None
es_audio = False

if audio_usuario is not None:
    entrada_final = audio_usuario
    es_audio = True
elif texto_usuario:
    entrada_final = texto_usuario

if entrada_final:
    # Mostrar mensaje del usuario
    texto_mostrar = "🎤 *(Mensaje de voz enviado)*" if es_audio else entrada_final
    st.session_state.mensajes.append({"rol": "user", "contenido": texto_mostrar})
    with st.chat_message("user"):
        st.markdown(texto_mostrar)

    # Generar respuesta de Estela
    with st.chat_message("assistant"):
        with st.spinner("Procesando, Señor..."):
            if es_audio:
                with open("temp_input.wav", "wb") as f:
                    f.write(entrada_final.getvalue())
                archivo_subido = client.files.upload(file="temp_input.wav")
                respuesta = st.session_state.chat.send_message(["Escucha mi orden y responde como Estela:", archivo_subido])
            else:
                respuesta = st.session_state.chat.send_message(entrada_final)

            texto_estela = respuesta.text
            st.markdown(texto_estela)
            st.session_state.mensajes.append({"rol": "assistant", "contenido": texto_estela})

            # Reproducir voz femenina automáticamente
            archivo_voz = "respuesta_estela.mp3"
            asyncio.run(generar_voz(texto_estela, archivo_voz))
            st.audio(archivo_voz, format="audio/mp3", autoplay=True)
