import streamlit as st
from google import genai
from PIL import Image
import time

st.set_page_config(page_title="AI Photo to Prompt", page_icon="📸")

# --- Session State ---
if "total_prompts" not in st.session_state:
    st.session_state.total_prompts = 0
if "last_status" not in st.session_state:
    st.session_state.last_status = "Ready"

# --- Sidebar Dashboard ---
with st.sidebar:
    st.header("📊 Dashboard")
    st.metric("Prompts Generated", st.session_state.total_prompts)
    st.write(f"**Status:** {st.session_state.last_status}")
    st.caption("Logs: Streamlit Cloud → Manage app → Logs")

st.title("AI Photo to Prompt Generator 📸")
st.write("Apni photo upload kariye aur uska detailed prompt paaiye!")

API_KEY = st.secrets["GEMINI_API_KEY"]
client = genai.Client(api_key=API_KEY)

uploaded_file = st.file_uploader("Photo choose kariye", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    img = Image.open(uploaded_file).convert("RGB")
    img.thumbnail((1024, 1024))
    st.image(img, caption="Aapki photo", use_container_width=True)

    if st.button("Prompt Nikaaliye"):
        st.session_state.last_status = "Processing..."

        # --- Loading animation + chhota game ---
        with st.spinner("AI photo dekh raha hai... thoda wait kariye"):
            game_placeholder = st.empty()
            game_placeholder.info(
                "🎮 Jab tak prompt ban raha hai, yeh chhota sa game kheliye:\n"
                "**Guess the number (1-10)** — sochiye kaunsa number hai!"
            )
            guess = st.text_input("Aapka guess (1-10):", key="guess_box")
            if guess:
                if guess.isdigit() and 1 <= int(guess) <= 10:
                    game_placeholder.success(f"Aapne {guess} choose kiya — Sahi ya galat? Prompt aane ke baad pata chalega! 😄")
                else:
                    game_placeholder.warning("1 se 10 ke beech number daaliye.")

            # --- Retry logic (2-3 baar) ---
            response = None
            for attempt in range(3):
                try:
                    response = client.models.generate_content(
                        model="gemini-3.8-flash",
                        contents=[
                            "Analyze this image and write a detailed image generation prompt in English "
                            "that could recreate this image. Include instructions to maintain the exact "
                            "facial features, identity, expression, and pose of the person. Do not alter the face. "
                            "Only output the prompt, nothing else.",
                            img
                        ]
                    )
                    break
                except Exception as e:
                    if attempt < 2:
                        st.warning(f"Server busy hai... dobara try kar raha hoon ({attempt+2}/3)...")
                        time.sleep(5)
                    else:
                        st.error(f"Server abhi busy hai, thodi der baad try kariye. Error: {e}")
                        st.session_state.last_status = "Error"

            if response is not None:
                st.session_state.total_prompts += 1
                st.session_state.last_status = "Success"
                st.success("Prompt mil gaya!")
                st.subheader("Aapka Prompt:")
                st.code(response.text, language=None)