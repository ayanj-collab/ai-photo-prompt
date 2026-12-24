import streamlit as st
from google import genai
from PIL import Image

st.set_page_config(page_title="AI Photo to Prompt", page_icon="📸")

# --- Session State for Dashboard ---
if "total_prompts" not in st.session_state:
    st.session_state.total_prompts = 0
if "last_status" not in st.session_state:
    st.session_state.last_status = "Ready"

# --- Sidebar Dashboard ---
with st.sidebar:
    st.header("📊 Dashboard")
    st.metric("Prompts Generated", st.session_state.total_prompts)
    st.write(f"**Status:** {st.session_state.last_status}")
    st.caption("Note: For detailed logs, check Streamlit Cloud → Manage app → Logs.")

# --- Main App ---
st.title("AI Photo to Prompt Generator 📸")
st.write("Apni photo upload kariye aur uska detailed prompt paaiye!")

# Apni API key daaliye (ya Secrets use kariye)
API_KEY = st.secrets["GEMINI_API_KEY"]
client = genai.Client(api_key=API_KEY)

uploaded_file = st.file_uploader("Photo choose kariye", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    img = Image.open(uploaded_file)
    st.image(img, caption="Aapki photo", use_container_width=True)

    if st.button("Prompt Nikaaliye"):
        with st.spinner("AI photo dekh raha hai..."):
            try:
                st.session_state.last_status = "Processing..."
                response = client.models.generate_content(
                    model="gemini-3.8-flash",
                    contents=[
                        {
                            "role": "user",
                            "parts": [
                                {
                                    "text": (
                                        "Analyze this image and write a detailed image generation prompt in English "
                                        "that could recreate this image. Include instructions to maintain the exact "
                                        "facial features, identity, expression, and pose of the person. Do not alter the face. "
                                        "Only output the prompt, nothing else."
                                    )
                                },
                                img
                            ]
                        }
                    ]
                )
                st.session_state.total_prompts += 1
                st.session_state.last_status = "Success"
                st.success("Prompt mil gaya!")
                st.subheader("Aapka Prompt:")
                st.code(response.text, language=None)  # copy button ke saath
            except Exception as e:
                st.session_state.last_status = f"Error: {str(e)}"
                st.error(f"Error: {e}")