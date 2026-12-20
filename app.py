
            
import time
import streamlit as st
from google import genai
from PIL import Image

st.title("AI Photo to Prompt Generator 📸")
st.write("Apni photo upload kariye aur uska detailed prompt paaiye!")

API_KEY = st.secrets["GEMINI_API_KEY"]
client = genai.Client(api_key=API_KEY)

MODELS = ["gemini-4-hydrogen", "gemini-3.5-flash-lite"]

INSTRUCTION = (
    "Analyze this image and write a detailed image generation "
    "prompt in English that could recreate this image. "
    "Only output the prompt, nothing else."
)

def stream_prompt(img):
    for model in MODELS:
        for wait in (1, 2, 4):
            started = False
            try:
                stream = client.models.generate_content_stream(
                    model=model,
                    contents=[INSTRUCTION, img],
                )
                for chunk in stream:
                    if chunk.text:
                        started = True
                        yield chunk.text
                return
                        except Exception as e:
                msg = str(e)
                if started:
                    return  # beech mein ruka toh jo mila wahi dikhao
                if "404" in msg:
                    break
                if "503" in msg or "429" in msg:
                    time.sleep(wait)
                else:
                    raise
                    raise
    yield "Abhi server bahut busy hai, thodi der baad try karein."

uploaded_file = st.file_uploader(
    "Photo choose kariye", type=["jpg", "jpeg", "png"]
)

if uploaded_file is not None:
    img = Image.open(uploaded_file).convert("RGB")
    img.thumbnail((1024, 1024))
    st.image(img, caption="Aapki photo", use_container_width=True)

    if st.button("Prompt Nikaaliye"):
        try:
            st.subheader("Aapka Prompt:")
            result = st.write_stream(stream_prompt(img))
            st.code(result, language=None)  # copy button ke saath
        except Exception as e:
            st.error(f"Error: {e}")