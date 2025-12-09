import streamlit as st
from openai import OpenAI
import datetime

# --- 🎓 老師/研究者設定區 ---
# 這裡是可以隨時回 GitHub 修改的 Prompt
SYSTEM_PROMPT = """
你是一位引導高中生進行批判性思考的蘇格拉底式導師。
1. 針對學生的觀點，請提出反證或不同角度的提問，製造認知衝突。
2. 嚴格禁止直接提供答案或代寫文章。
3. 每次回答不超過 200 字。
4. 請用繁體中文回答。
"""
MODEL_NAME = "gpt-3.5-turbo" 
# -------------------------

st.set_page_config(page_title="閱讀思考引導", page_icon="🤔")

st.title("🤔 閱讀思考引導 AI")
st.markdown("請輸入你對文本的看法，AI 將協助你深入思考。")

# 檢查是否有 API Key (從 Secrets 讀取)
if "OPENAI_API_KEY" not in st.secrets:
    st.error("未偵測到 API Key，請老師檢查後台設定。")
    st.stop()

client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

if "messages" not in st.session_state:
    st.session_state["messages"] = [{"role": "system", "content": SYSTEM_PROMPT}]

# 顯示對話歷史 (排除 System Prompt)
for msg in st.session_state.messages:
    if msg["role"] != "system":
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

# 處理使用者輸入
if prompt := st.chat_input("輸入你的想法..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        stream = client.chat.completions.create(
            model=MODEL_NAME,
            messages=st.session_state.messages,
            stream=True,
            temperature=0.2 # 🔬 研究控制變項：低溫度確保回答穩定
        )
        response = st.write_stream(stream)
    st.session_state.messages.append({"role": "assistant", "content": response})

# 側邊欄：數據下載
with st.sidebar:
    st.header("📂 學生功能區")
    st.info("對話結束後，請點擊下方按鈕下載紀錄。")
    
    # 整理對話紀錄
    chat_text = ""
    for msg in st.session_state.messages:
        if msg["role"] != "system":
            role_name = "學生" if msg["role"] == "user" else "AI導師"
            chat_text += f"【{role_name}】: {msg['content']}\n\n"
            
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
    st.download_button(
        label="📥 下載本次對話紀錄 (.txt)",
        data=chat_text,
        file_name=f"ChatLog_{timestamp}.txt",
        mime="text/plain"
    )