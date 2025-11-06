import streamlit as st

st.set_page_config(page_title="Medi24x7", page_icon="📰", layout="centered")

# Inject custom CSS
st.markdown("""
    <style>
    /* Main App Background */
    .stApp {
        background-image: linear-gradient(to right top, #000000, #0f0a0d, #171219, #191923, #16212e,
                                          #15263a, #132b46, #113053, #392c5c, #601d54, #7d023b, #880a16);
        background-attachment: fixed;
        background-size: cover;
        color: white;
    }

    /* Sidebar Background */
    section[data-testid="stSidebar"] {
        background-image: linear-gradient(to bottom right, #0a0a0a, #1a1a1a, #292929, #111827);
        color: white;
    }

    /* Transparent Header */
    header[data-testid="stHeader"] {
        background: transparent !important;
    }
    header[data-testid="stHeader"]::before {
        content: none !important;
    }

    /* Text Styling */
    .stSidebar, .stSidebar label, .stSidebar select, .stSidebar div, .stSidebar span {
        color: white !important;
    }

    /* Title Styling */
    h1, h2, h3, h4, h5, h6 {
        color: white !important;
        font-weight: bold;
    }

    /* Upload Section */
    div[data-testid="stFileUploader"] > section {
        background: rgba(255, 255, 255, 0.08);
        border: 2px dashed rgba(255, 255, 255, 0.3);
        border-radius: 15px;
        padding: 1.5rem;
        text-align: center;
        transition: all 0.3s ease-in-out;
    }

    div[data-testid="stFileUploader"] > section:hover {
        border-color: #ff007f;
        background: rgba(255, 255, 255, 0.15);
        transform: scale(1.03);
        box-shadow: 0 0 20px rgba(255, 0, 127, 0.3);
    }

    div[data-testid="stFileUploader"] label {
        color: #ff66b2 !important;
        font-weight: bold;
        font-size: 1rem;
    }

    div[data-testid="stFileUploader"] svg {
        color: #ff66b2 !important;
        width: 30px;
        height: 30px;
    }

    /* --- 💬 Chat Input Styling --- */
    div[data-testid="stChatInput"] {
        position: fixed;
        bottom: 12vh;  /* 🔥 20% up from the bottom */
        left: 50%;
        transform: translateX(-50%);
        width: 45%;
        background: rgba(255, 255, 255, 0.08);
        border-radius: 50px;
        box-shadow: 0 0 15px rgba(255, 0, 127, 0.4);
        border: 1.5px solid rgba(255, 102, 178, 0.5);
        backdrop-filter: blur(10px);
        transition: all 0.3s ease-in-out;
        z-index: 1000;
    }

    div[data-testid="stChatInput"]:hover {
        background: rgba(255, 255, 255, 0.15);
        box-shadow: 0 0 25px rgba(255, 0, 127, 0.6);
        border-color: #ff66b2;
        transform: translateX(-50%) scale(1.02);
    }

    div[data-testid="stChatInput"] textarea {
        color: white !important;
        background: transparent !important;
        border: none !important;
        font-size: 1.05rem !important;
        font-weight: 500 !important;
        height: 45px !important;
        padding: 0.8rem 1.2rem !important;
    }

    div[data-testid="stChatInput"] textarea:focus {
        outline: none !important;
        box-shadow: none !important;
    }

    /* Send Button Glow */
    button[kind="primary"] {
        background: linear-gradient(90deg, #ff007f, #ff66b2);
        color: white !important;
        border: none !important;
        border-radius: 50px !important;
        padding: 0.6rem 1.3rem !important;
        font-weight: bold !important;
        transition: all 0.3s ease-in-out;
        box-shadow: 0 0 15px rgba(255, 0, 127, 0.4);
    }

    button[kind="primary"]:hover {
        background: linear-gradient(90deg, #ff3399, #ff80c0);
        box-shadow: 0 0 25px rgba(255, 0, 127, 0.8);
        transform: scale(1.05);
    }

    /* Transparent Footer */
    footer {
        background: transparent !important;
    }
    </style>
""", unsafe_allow_html=True)

# Main content
st.title("🩺 :rainbow[Medi24x7]: Personal AI Doctor")

# Sidebar content
st.sidebar.header("⚙️ Model Settings")
model_choice = st.sidebar.selectbox("Select OpenAI Model", ["gpt-4o-mini", "gpt-4o", "gpt-4-turbo", "gpt-3.5-turbo"])

# File upload section
st.subheader("📎 Upload your medical report")
uploaded_file = st.file_uploader("Choose a file", type=["pdf", "jpg", "png", "jpeg"])

if uploaded_file is not None:
    st.success(f"✅ File '{uploaded_file.name}' uploaded successfully!")

# --- Stylish Chat Input ---
prompt = st.chat_input("💬 Ask anything about your medical report...")

if prompt:
    st.chat_message("user").markdown(f"**You:** {prompt}")
    st.chat_message("assistant").markdown("🤖 Working on your query...")
