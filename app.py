import streamlit as st
import os
from medical_agent import MedicalAgent

# 1. Page Configuration
st.set_page_config(
    page_title="MedPulse AI - Medical Assistant",
    page_icon="🩺",
    layout="centered",
    initial_sidebar_state="expanded"
)

# 2. Helper to load custom CSS
def load_css(file_path):
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Load the premium glassmorphism dark-theme styles
load_css(os.path.join(os.path.dirname(__file__), "style.css"))

# 3. Sidebar setup for Settings & Status
st.sidebar.markdown("<h2 style='text-align: center; color: #0ea5e9;'>⚙️ Configuration</h2>", unsafe_allow_html=True)
st.sidebar.markdown("---")

# Gemini API Key input
api_key = st.sidebar.text_input(
    "Gemini API Key (Optional)",
    type="password",
    help="Enter your Gemini API key to activate full Generative AI capabilities. If left blank, the assistant will run in Local Mode.",
    placeholder="AIzaSy..."
)

# Model selection dropdown in sidebar
model_option = st.sidebar.selectbox(
    "Gemini Model Choice",
    options=["gemini-2.5-flash", "gemini-2.5-pro", "gemini-2.0-flash", "gemini-1.5-flash", "gemini-1.5-pro"],
    index=0,
    help="Select the Gemini model version. 'flash' models are faster; 'pro' models are more advanced."
)

# Status section based on API Key presence
st.sidebar.markdown("### Assistant Status")
if api_key:
    st.sidebar.success(f"🤖 Gemini {model_option} Active")
    st.sidebar.info(f"The chatbot is now powered by {model_option} and can discuss any health topic.")
else:
    st.sidebar.warning("💾 Local Database Mode Active")
    st.sidebar.info("No API Key entered. The chatbot will guide you on 5 local symptoms: Fever, Headache, Cough, Stomach Ache, and Sore Throat.")

# Quick Symptom Reference Guide
st.sidebar.markdown("### 📚 Local Symptom Guide")
st.sidebar.markdown(
    "- **fever** -> High temperature details\n"
    "- **headache** -> Pain and relief guides\n"
    "- **cough** -> Respiratory wellness guides\n"
    "- **stomach ache** -> Digestive comfort steps\n"
    "- **sore throat** -> Pharyngeal relief tips"
)

st.sidebar.markdown("---")
# Clear conversation history button
if st.sidebar.button("🧹 Clear Chat History", use_container_width=True):
    st.session_state.messages = [
        {"role": "assistant", "content": "👋 Hello! I am your AI Medical Assistant. How can I help you today? Feel free to ask about your symptoms or select a quick option below."}
    ]
    st.rerun()

# 4. Instantiate the MedicalAgent
# Streamlit reruns on state changes; caching or re-initializing the agent with the api key is needed.
agent = MedicalAgent(api_key=api_key if api_key else None, model_name=model_option)

# 5. Header Section
st.markdown(
    """
    <div class="header-container">
        <h1 class="header-title">🩺 MedPulse Assistant</h1>
        <p class="header-subtitle">Your interactive, educational assistant for health queries and symptom guidance.</p>
    </div>
    """,
    unsafe_allow_html=True
)

# 6. Critical Medical Disclaimer (Required)
st.markdown(
    """
    <div class="disclaimer-card">
        <div class="disclaimer-title">
            ⚠️ IMPORTANT MEDICAL NOTICE
        </div>
        <p class="disclaimer-text">
            This chatbot is strictly for <strong>educational and informational purposes only</strong>. It does not provide medical diagnoses, treatment, or professional clinical advice. 
            Always consult a qualified healthcare professional for medical concerns. 
            <strong>If you are experiencing a medical emergency, immediately call your local emergency services (like 911).</strong>
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

# 7. Initialize Chat History in Session State
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "👋 Hello! I am your AI Medical Assistant. How can I help you today? Feel free to ask about your symptoms or select a quick option below."}
    ]

# 8. Interactive Quick Symptom Buttons
st.markdown("<p style='color: #94a3b8; font-size: 0.95rem; margin-bottom: 8px; font-weight: 600;'>⚡ Quick Symptom Check:</p>", unsafe_allow_html=True)
cols = st.columns(5)
quick_symptoms = [
    ("🤒 Fever", "I have a fever"),
    ("💆 Headache", "I have a headache"),
    ("💨 Cough", "I have a cough"),
    ("🤢 Stomach Ache", "I have a stomach ache"),
    ("🗣️ Sore Throat", "I have a sore throat")
]

# When a quick select button is clicked, we process it as a chat input
clicked_symptom = None
for idx, (label, val) in enumerate(quick_symptoms):
    if cols[idx].button(label, key=f"symptom_btn_{idx}", use_container_width=True):
        clicked_symptom = val

# 9. Main Chat Rendering Area
# Render existing messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 10. Handle User Input
user_input = st.chat_input("Ask about symptoms, wellness tips, or healthy habits...")

# Combine text input or quick button click
query_to_process = None
if user_input:
    query_to_process = user_input
elif clicked_symptom:
    query_to_process = clicked_symptom

if query_to_process:
    # 1. Add User message to chat history
    st.session_state.messages.append({"role": "user", "content": query_to_process})
    with st.chat_message("user"):
        st.markdown(query_to_process)
        
    # 2. Generate response using agent
    with st.chat_message("assistant"):
        with st.spinner("Processing medical guidance..."):
            response = agent.query(query_to_process)
            st.markdown(response)
            
    # 3. Add assistant response to history
    st.session_state.messages.append({"role": "assistant", "content": response})
    st.rerun()
