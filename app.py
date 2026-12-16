import streamlit as st
from google import genai
from PIL import Image

st.title("AI Photo to Prompt Generator 📸")
st.write("Apni photo upload kariye aur uska detailed prompt paaiye!")

API_KEY = st.secrets["GEMINI_API_KEY"]
client = genai.Client(api_key=API_KEY)

uploaded_file = st.file_uploader("Photo choose kariye", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    img = Image.open(uploaded_file)
    st.image(img, caption="Aapki photo", use_container_width=True)
    if st.button("Prompt Nikaaliye"):
        with st.spinner("AI photo dekh raha hai..."):
            try:
                response = client.models.generate_content(
                    model="gemini-4-hydrogen",
                    contents=[
                        "Analyze this image and write a detailed image generation prompt in English that could recreate this image. Only output the prompt, nothing else.",
                        img
                    ]
                )
                st.success("Prompt mil gaya!")
                st.text_area("Aapka Prompt:", response.text, height=200)
            except Exception as e:
                st.error(f"Error: {e}")
