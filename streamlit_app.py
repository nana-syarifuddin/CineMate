import os
import streamlit as st
from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

# ---------- UI CONFIGURATION ----------
st.set_page_config(
    page_title="CineMate 🎬",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- CUSTOM CSS ----------
st.markdown(
    """
    <style>
    .main { background-color: #0f1117; color: #E0E0E0; }
    .stChatMessage { background-color: #1b1f2a !important; border-radius: 12px; padding: 10px; }
    .user { color: #F8D448 !important; }
    .assistant { color: #8AE9FF !important; }
    .title { font-size: 2rem; font-weight: bold; color: #F8D448; }
    .subtitle { opacity: 0.9; margin-bottom: 1rem; }
    .pill { display:inline-block; padding: 6px 12px; background-color: #232738; border-radius: 999px; margin: 4px; font-size: 12px; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- LOAD API KEY ----------
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY", "")
if not api_key:
    st.error("🔑 API Key tidak ditemukan! Tambahkan GOOGLE_API_KEY ke file .env atau Streamlit Secrets.")
    st.stop()

os.environ["GOOGLE_API_KEY"] = api_key

# ---------- SIDEBAR CONFIG ----------
with st.sidebar:
    st.markdown("## 🎛 Pengaturan CineMate")
    style = st.selectbox(
        "🎙 Pilih gaya bahasa AI:",
        ["Ramah & Netral", "Santai & Gaul", "Semi Formal & Informatif"]
    )
    mood = st.selectbox(
        "😊 Mood nonton kamu:",
        ["Bebas", "Senang", "Sedih", "Tegang", "Baper", "Butuh ketawa", "Malam minggu"]
    )
    temperature = st.slider("🔥 Kreativitas (temperature)", 0.0, 1.2, 0.7, 0.1)

    st.divider()
    if st.button("🗑️ Hapus Riwayat Chat", use_container_width=True):
        st.session_state["chat_history"] = []
        st.success("Riwayat chat berhasil dihapus!")

# ---------- GEMINI MODEL ----------
def load_llm():
    if "llm" not in st.session_state:
        st.session_state["llm"] = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=temperature)
    return st.session_state["llm"]

llm = load_llm()

# ---------- SYSTEM PROMPT ----------
def get_system_prompt():
    style_instruction = {
        "Ramah & Netral": "Gunakan bahasa sopan dan jelas.",
        "Santai & Gaul": "Gunakan bahasa santai seperti teman ngobrol.",
        "Semi Formal & Informatif": "Gunakan bahasa semi formal dan edukatif."
    }[style]

    mood_instruction = "" if mood == "Bebas" else f"Berikan rekomendasi film yang cocok untuk mood '{mood}'."

    return (
        "Kamu adalah CineMate, asisten AI ahli film. "
        f"{style_instruction} "
        f"{mood_instruction} "
        "Berikan rekomendasi film dengan alasan, tanpa spoiler, dan sorot judul film dengan **bold**."
    )

def get_chat_history():
    if "chat_history" not in st.session_state:
        st.session_state["chat_history"] = [
            SystemMessage(content=get_system_prompt())
        ]
    return st.session_state["chat_history"]

chat_history = get_chat_history()

# ---------- HEADER ----------
st.markdown("<div class='title'>🎬 CineMate</div>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>Asisten AI rekomendasi film yang memahami selera kamu!</div>", unsafe_allow_html=True)

# ---------- QUICK ACTIONS ----------
with st.expander("✨ Coba pertanyaan populer"):
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("🎭 Film Drama Sedih"):
            st.session_state["prefill"] = "Rekomendasikan film drama sedih yang mengharukan tapi berkualitas."
    with col2:
        if st.button("😆 Film Komedi Lucu"):
            st.session_state["prefill"] = "Rekomendasikan film komedi yang super lucu dan ringan."
    with col3:
        if st.button("💥 Action Seru"):
            st.session_state["prefill"] = "Rekomendasikan film action penuh adrenalin dan mind-blowing!"

# ---------- DISPLAY CHAT ----------
for message in chat_history[1:]:
    with st.chat_message("User" if isinstance(message, HumanMessage) else "CineMate 🎬"):
        st.markdown(message.content)

# ---------- USER INPUT ----------
prefill = st.session_state.get("prefill", "")
user_input = st.chat_input(prefill or "Tanyakan sesuatu tentang film...")
st.session_state["prefill"] = ""  # Reset setelah digunakan

if user_input:
    chat_history.append(HumanMessage(content=user_input))
    with st.chat_message("User"):
        st.markdown(user_input)

    response = llm.invoke(chat_history)
    chat_history.append(response)
    with st.chat_message("CineMate 🎬"):
        st.markdown(response.content)

