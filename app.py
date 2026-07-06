import os
import io
import streamlit as st
from dotenv import dotenv_values
from google import genai
from google.genai import types

# 強制只讀取專案根目錄下的 .env 檔案，忽略系統/全域環境變數
env_path = os.path.join(os.path.dirname(__file__), '.env')
local_env = dotenv_values(env_path)
GEMINI_API_KEY = local_env.get("GEMINI_API_KEY")

# 初始化 Session State 以進行轉檔與上傳控制
if "uploader_key" not in st.session_state:
    st.session_state.uploader_key = 0
if "transcript" not in st.session_state:
    st.session_state.transcript = None
if "last_uploaded_file" not in st.session_state:
    st.session_state.last_uploaded_file = None

# Streamlit 網頁 GUI 設定
st.set_page_config(
    page_title="本地端語音轉文字工具",
    page_icon="🎙️",
    layout="centered"
)

# 套用現代精緻的 styling 樣式
st.markdown("""
<style>
    .main {
        background-color: #0f172a;
        color: #f8fafc;
    }
    /* 主要按鈕 (開始轉換, 一鍵下載) */
    div[data-testid="stBaseButton-primary"] > button {
        background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%) !important;
        color: white !important;
        border: none !important;
        padding: 10px 20px !important;
        border-radius: 8px !important;
        font-weight: bold !important;
        transition: all 0.3s ease !important;
    }
    div[data-testid="stBaseButton-primary"] > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 4px 12px rgba(99, 102, 241, 0.4) !important;
    }
    /* 次要按鈕 (重新轉檔) */
    div[data-testid="stBaseButton-secondary"] > button {
        background-color: #1e293b !important;
        color: #94a3b8 !important;
        border: 1px solid #334155 !important;
        padding: 10px 20px !important;
        border-radius: 8px !important;
        font-weight: bold !important;
        transition: all 0.3s ease !important;
    }
    div[data-testid="stBaseButton-secondary"] > button:hover {
        background-color: #334155 !important;
        color: #f8fafc !important;
        border-color: #475569 !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2) !important;
    }
    /* 隱藏右上角 Deploy 按鈕 */
    div[data-testid="stDeployButton"] {
        display: none !important;
    }
    button[data-testid="stHeaderDeployButton"] {
        display: none !important;
    }
</style>
""", unsafe_allow_html=True)

st.title("🎙️ 本地端語音轉文字工具")
st.markdown("---")

# 資安與金鑰驗證防禦
if not GEMINI_API_KEY:
    st.error("🚨 **資安錯誤：未檢測到 GEMINI_API_KEY 環境變數！**")
    st.markdown("""
    **如何修復此問題：**
    1. 在專案目錄下複製 `.env.example` 並重新命名為 `.env`。
    2. 將您的真實 Gemini API 金鑰填入 `.env` 檔案中，如下所示：
       ```env
       GEMINI_API_KEY=AIzaSy...
       ```
    3. 設定完成後，請重新啟動 Streamlit 服務。
    """)
    st.stop()

st.markdown("##### 📁 請上傳或拖曳您要轉換的錄音檔案")

# 支援拖曳音訊檔案 (mp3, wav, m4a, ogg)
uploaded_file = st.file_uploader(
    "支援格式：mp3, wav, m4a, ogg",
    type=["mp3", "wav", "m4a", "ogg"],
    label_visibility="collapsed",
    key=f"audio_uploader_{st.session_state.uploader_key}"
)

if uploaded_file is not None:
    # 檢查是否上傳了新檔案，如果是，重置轉檔文字
    if st.session_state.last_uploaded_file != uploaded_file.name:
        st.session_state.last_uploaded_file = uploaded_file.name
        st.session_state.transcript = None

    # 顯示檔案基本資訊與播放器
    st.info(f"📋 檔案名稱: {uploaded_file.name} | 大小: {uploaded_file.size / (1024*1024):.2f} MB | 類型: {uploaded_file.type}")
    st.audio(uploaded_file, format=uploaded_file.type)
    
    # 如果尚未轉換，顯示開始轉換按鈕
    if st.session_state.transcript is None:
        if st.button("🚀 開始轉換文字稿", type="primary", use_container_width=True):
            progress_placeholder = st.empty()
            
            with progress_placeholder.container():
                st.info("⏳ 正在處理中...")
                progress_bar = st.progress(0)
                
            try:
                # 建立 Gemini Client，並顯式傳入金鑰以避免其自動去抓系統全域變數
                client = genai.Client(api_key=GEMINI_API_KEY)
                
                # 使用 BytesIO 將上傳的檔案讀入記憶體
                progress_bar.progress(30)
                audio_bytes = io.BytesIO(uploaded_file.getvalue())
                
                # 上傳音訊檔案到 Gemini Files API (支援大型音訊檔案)
                uploaded_gfile = client.files.upload(
                    file=audio_bytes,
                    config={"mime_type": uploaded_file.type}
                )
                
                progress_bar.progress(60)
                
                # 設定強制聽寫 Prompt
                prompt = "請將這段錄音檔案轉換為文字稿。請精準聽寫，不要省略字句，也不需要加入任何額外的解釋或評論。"
                
                # 呼叫 gemini-2.5-flash 進行語音聽寫
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=[uploaded_gfile, prompt]
                )
                
                progress_bar.progress(90)
                st.session_state.transcript = response.text
                
                # 清除進度條並顯示成功
                progress_placeholder.empty()
                st.success("✅ 轉換成功！")
                st.rerun()
                
            except Exception as e:
                progress_placeholder.empty()
                st.error(f"❌ 語音識別過程中發生錯誤: {str(e)}")
                
            finally:
                # 資安與隱私銷毀防禦：轉換完成後即時刪除上傳至 Google 端的暫存檔案
                if 'uploaded_gfile' in locals() and uploaded_gfile is not None:
                    try:
                        client.files.delete(name=uploaded_gfile.name)
                    except Exception:
                        pass # 靜默處理，避免影響使用者體驗
    else:
        # 呈現文字預覽區域
        st.markdown("### 📄 逐字稿預覽")
        st.text_area("轉換結果", value=st.session_state.transcript, height=300, label_visibility="collapsed")
        
        # 功能按鈕列
        col1, col2 = st.columns(2)
        with col1:
            # 提供 Streamlit 下載按鈕，允許使用者一鍵下載為 .txt 檔案
            st.download_button(
                label="💾 一鍵下載逐字稿 (.txt)",
                data=st.session_state.transcript,
                file_name=f"transcript_{os.path.splitext(uploaded_file.name)[0]}.txt",
                mime="text/plain",
                type="primary",
                use_container_width=True
            )
        with col2:
            # 重新轉檔按鈕 (清除先前的文字檔及選擇的檔案)
            if st.button("🔄 重新轉檔", type="secondary", use_container_width=True):
                st.session_state.transcript = None
                st.session_state.last_uploaded_file = None
                st.session_state.uploader_key += 1
                st.rerun()
else:
    st.info("💡 提示：請先上傳音訊檔案後點擊轉換按鈕。")
