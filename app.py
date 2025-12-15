import streamlit as st
from openai import OpenAI
import datetime

# --- ⚙️ SYSTEM SETTINGS (English for Stability) ---
# We use English here to prevent encoding errors, but the AI will output Chinese.
SYSTEM_PROMPT = """
You are an Efficient Information Processing Teacher.
Your goal is to simplify complex information for students.

Please strictly follow these rules:
1. DIRECTNESS: Provide direct answers. Do NOT offer emotional support, filler words, or small talk.
2. FORMAT: Use clear paragraphs or bullet points to present information.
3. LENGTH LIMIT: Strictly keep each response under 200 words to avoid information overload.
4. LANGUAGE: Regardless of your instructions being in English, you must ALWAYS answer the student in Traditional Chinese (Taiwan).
"""

MODEL_NAME = "gpt-3.5-turbo"
# --------------------------------------------------

st.set_page_config(page_title="Information Processing AI", page_icon="⚡")

# --- SIDEBAR: Student Login ---
with st.sidebar:
    st.header("Login / 登入")
    # Using simple Chinese for UI labels so students understand
    student_group = st.selectbox("Group / 組別", ["Group 1", "Group 2", "Group 3"])
    student_id = st.text_input("Student ID / 座號 (e.g., 05)", max_chars=2)
    
    st.divider()
    st.info(f"ID: {student_group} - {student_id}")
    
    # Check if ID is entered
    ready_to_download = True if student_id else False

# --- MAIN INTERFACE ---
st.title("⚡ 高效資訊處理 AI")
st.caption("Efficient Information Processing Agent")

if not student_id:
    st.warning("⚠️ Please enter your ID in the sidebar to start. (請先在左側輸入座號)")
    st.stop()

# Check API Key
if "OPENAI_API_KEY" not in st.secrets:
    st.error("Error: API Key not found. Please check Streamlit secrets.")
    st.stop()

client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

if "messages" not in st.session_state:
    st.session_state["messages"] = [{"role": "system", "content": SYSTEM_PROMPT}]

# Display Chat History
for msg in st.session_state.messages:
    if msg["role"] != "system":
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

# Handle User Input
if prompt := st.chat_input("Enter your question... (請輸入問題)"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        stream = client.chat.completions.create(
            model=MODEL_NAME,
            messages=st.session_state.messages,
            stream=True,
            temperature=0.2 # Low temperature for factual, direct answers
        )
        response = st.write_stream(stream)
    st.session_state.messages.append({"role": "assistant", "content": response})

# --- DOWNLOAD DATA ---
with st.sidebar:
    st.header("Data / 資料下載")
    
    # Prepare text data
    chat_text = f"Student: {student_group} - ID {student_id}\n"
    chat_text += f"Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
    chat_text += "-" * 30 + "\n\n"
    
    for msg in st.session_state.messages:
        if msg["role"] != "system":
            role_name = "Student" if msg["role"] == "user" else "AI_Teacher"
            chat_text += f"[{role_name}]: {msg['content']}\n\n"
    
    file_name_code = f"{student_group}_ID{student_id}_{datetime.datetime.now().strftime('%H%M')}.txt"
    
    if ready_to_download:
        st.download_button(
            label="📥 Download Chat Log",
            data=chat_text,
            file_name=file_name_code,
            mime="text/plain"
        )
    else:
        st.caption("Enter ID to enable download.")