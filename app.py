import streamlit as st
import requests
from deep_translator import GoogleTranslator
from PIL import Image
import pytesseract
import os

st.set_page_config(page_title="Asistente para Resolver Examenes AI")
st.title("🤖 Asistente Examenes AI")

# API KEY desde secrets
api_key = os.environ.get("API_KEY")
assert api_key is not None, "API_KEY no encontrada en secrets."

# -----------------
# Función para pedir respuesta al modelo
def get_gpt_response(prompt):
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": "openai/gpt-3.5-turbo",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.5
    }
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
    except Exception as e:
        return f"Error consultando OpenRouter: {str(e)}"

# -----------------
# Función traducción
def traducir_al_espanol(texto):
    try:
        return GoogleTranslator(source='auto', target='es').translate(texto)
    except:
        return "(⚠️ Traducción no disponible)"

# -----------------
# Menú lateral
opcion = st.sidebar.selectbox(
    "Elige modo",
    ("Chat IA", "OCR Imagen", "Calificar Examen", "Calificar desde Imagen")
)

# ----------------------------------------------------------------------
# 🔹 MODO 1: CHAT IA
# ----------------------------------------------------------------------
if opcion == "Chat IA":
    st.header("💬 Chat con la IA")

    pregunta = st.text_area("Escribe algo para preguntarle:")

    if st.button("Enviar pregunta"):
        if pregunta.strip():
            respuesta = get_gpt_response(pregunta)

            with st.expander("🔽 Ver respuesta original en inglés"):
                st.write(respuesta)

            traduccion = traducir_al_espanol(respuesta)
            st.write("### Respuesta en español:")
            st.write(traduccion)
        else:
            st.warning("✍️ Escribe una pregunta para continuar.")

# ----------------------------------------------------------------------
# 🔹 MODO 2: OCR IMAGEN
# ----------------------------------------------------------------------
elif opcion == "OCR Imagen":
    st.header("🖼️ Reconocer Texto en Imagen")
    archivo = st.file_uploader("Sube una imagen", type=["png", "jpg", "jpeg"])

    if archivo:
        imagen = Image.open(archivo)
        st.image(imagen, caption="Imagen subida", use_column_width=True)

        texto = pytesseract.image_to_string(imagen)

        with st.expander("🔽 Texto detectado (sin traducir)"):
            st.write(texto)

        if texto.strip():
            traduccion = traducir_al_espanol(texto)
            st.write("### Traducción a español:")
            st.write(traduccion)
        else:
            st.warning("No se detectó texto para traducir.")

# ----------------------------------------------------------------------
# 🔥 MODO 3: CALIFICAR EXAMEN (texto manual)
# ----------------------------------------------------------------------
elif opcion == "Calificar Examen":
    st.header("📘 Calificar Examen Automáticamente")

    preguntas = st.text_area("✏️ Preguntas del examen (opcional):")
    respuestas_correctas = st.text_area("📗 Respuestas correctas (una por línea):")
    respuestas_alumno = st.text_area("👤 Respuestas del alumno (una por línea):")

    if st.button("Calificar"):
        if not respuestas_correctas.strip() or not respuestas_alumno.strip():
            st.warning("Debes ingresar respuestas correctas y del alumno.")
        else:
            prompt = f"""
Eres un calificador de exámenes.

PREGUNTAS:
{preguntas}

RESPUESTAS CORRECTAS:
{respuestas_correctas}

RESPUESTAS DEL ALUMNO:
{respuestas_alumno}

Compara cada respuesta, explica, califica sobre 100 y da retroalimentación final.
"""

            result = get_gpt_response(prompt)

            with st.expander("🔽 Ver respuesta original en inglés"):
                st.write(result)

            st.write("### Resultado del examen (español):")
            st.write(traducir_al_espanol(result))

# ----------------------------------------------------------------------
# 🖼️🔥 MODO 4: CALIFICAR EXAMEN DESDE IMAGEN
# ----------------------------------------------------------------------
elif opcion == "Calificar desde Imagen":
    st.header("📸 Calificar Examen desde Imagen")

    respuestas_correctas = st.text_area("📗 Respuestas correctas (una por línea):")

    archivo = st.file_uploader("Sube foto del examen", type=["png", "jpg", "jpeg"])

    if archivo and respuestas_correctas.strip():
        imagen = Image.open(archivo)
        st.image(imagen, caption="Imagen del examen", use_container_width=True)

        # OCR
        texto_detectado = pytesseract.image_to_string(imagen)

        with st.expander("🔽 Ver texto detectado de la imagen (sin traducir)"):
            st.write(texto_detectado)

        # Generar prompt
        prompt = f"""
Extrae del texto siguiente las respuestas del alumno y califícalas.

TEXTO DETECTADO:
{texto_detectado}

RESPUESTAS CORRECTAS:
{respuestas_correctas}

Haz una tabla con:

- Pregunta
- Respuesta alumno
- Respuesta correcta
- Correcto/Incorrecto
- Explicación breve

Luego da una nota sobre 100 y feedback final.
"""

        if st.button("Calificar examen desde imagen"):
            result = get_gpt_response(prompt)

            #with st.expander("🔽 Ver respuesta original en inglés"):
                #st.write(result)

            st.write("### Resultado en español:")
            st.write(traducir_al_espanol(result))

    else:
        st.info("Sube la imagen y escribe las respuestas correctas para continuar.")

# ----------------------------------------------------------------------
st.caption("Asistente para calificar examenes")



