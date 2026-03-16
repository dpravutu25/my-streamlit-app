import streamlit as st
from langchain_groq import ChatGroq

st.set_page_config(page_title="My AI Chat", layout="centered")
st.title("🤖 The Groq Chatbot")
st.write("A fully integrated, memory-enabled AI assistant.")

# --- 1. THE SIDEBAR ---
with st.sidebar:
    st.header("⚙️ Configuration")
    user_api_key = st.text_input("Enter Groq API Key:", type="password")
    st.divider()

    st.header("🎭 Persona")
    persona = st.text_area(
        "System Prompt:",
        value="You are a helpful assistant.",
        height=150
    )

    if st.button("Reset Chat & Apply Persona", type="primary"):
        st.session_state.messages = []          # wipe the vault
        st.session_state.persona_applied = False # force re-injection
        st.rerun()

# --- 2. THE MEMORY VAULT ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- 3. SYSTEM PROMPT INJECTION (once per session / reset) ---
# KEY PATTERN: inject system prompt as message[0], but only once
if "persona_applied" not in st.session_state:
    st.session_state.persona_applied = False

if not st.session_state.persona_applied:
    st.session_state.messages.insert(0, {"role": "system", "content": persona})
    st.session_state.persona_applied = True

# --- 4. DISPLAY HISTORY (skip the system message — users don't need to see it) ---
for msg in st.session_state.messages:
    if msg["role"] == "system":
        continue                                # hide system prompt from chat UI
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- 5. CHAT INPUT & LOGIC ---
if user_query := st.chat_input("Message the AI..."):

    if not user_api_key:
        st.error("Please enter your API Key in the sidebar first!")
    else:
        # A. Save and display the user's message
        st.session_state.messages.append({"role": "user", "content": user_query})
        with st.chat_message("user"):
            st.markdown(user_query)

        # B. Initialize the Brain
        llm = ChatGroq(
            temperature=0.7,
            model_name="llama3-8b-8192",
            api_key=user_api_key
        )

        # C. Call the AI with the FULL vault (system prompt is already message[0])
        with st.spinner("AI is thinking..."):
            response = llm.invoke(st.session_state.messages)
            bot_answer = response.content

        # D. Save and display the AI's response
        st.session_state.messages.append({"role": "assistant", "content": bot_answer})
        with st.chat_message("assistant"):
            st.markdown(bot_answer)


# --- NGROK TUNNEL ---
from pyngrok import ngrok
import subprocess, time

ngrok.set_auth_token("YOUR_NGROK_TOKEN_HERE")
subprocess.Popen(["streamlit", "run", "app.py"])
time.sleep(5)
public_url = ngrok.connect(8501)
print("✅ Your app is live at:", public_url)
