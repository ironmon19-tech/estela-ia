# Stella // Nexus

Interfaz retro‑PC para Stella con:

- chats persistentes en SQLite
- selección de conversación
- eliminación de conversaciones
- temas de color
- contraseña `jojo3389`
- integración opcional con Ollama local

## Ejecutar

```bash
pip install -r requirements.txt
streamlit run app.py
```

Stella intentará conectarse a Ollama en `http://localhost:11434` usando `llama3.2`.

Puedes cambiarlo mediante variables:

```bash
OLLAMA_URL=http://localhost:11434 OLLAMA_MODEL=llama3.2 streamlit run app.py
```
