# 🎙️ 本地端語音轉文字工具 (Speech to Text Local App)

本專案是一個基於 **Streamlit Web GUI** 與 **Google Gemini 2.5 Flash** 的高效能地端語音聽寫工具。能快速將上傳的錄音檔案轉換為精準的逐字稿，支援下載為文字檔與重新轉檔功能。

---

## 📁 檔案清單與用途說明

以下為 `speech_to_text` 資料夾底下的所有檔案及其用途：

| 檔案 / 目錄 | 用途描述 |
| :--- | :--- |
| **`app.py`** | 專案的主應用程式核心程式碼，負責 Streamlit GUI 渲染、Gemini 整合、狀態控制（Session State）與音訊銷毀邏輯。 |
| **`requirements.txt`** | 專案相依之 Python 套件清單（包含 `streamlit`、`python-dotenv`、`google-genai`）。 |
| **`.env.example`** | 環境變數設定檔範本，供開源使用者複製並設定自己的 API 金鑰與 Conda 路徑。 |

---

## ⚙️ 環境配置與安裝

### 1. 建立 Conda 虛擬環境
請開啟 Anaconda / Miniconda 終端機，執行以下指令：

```bash
# 建立 Python 3.10 的虛擬環境
conda create -n your_enviroment_name python=3.10 -y

# 啟用該虛擬環境
conda activate your_enviroment_name

# 安裝專案所依賴的套件
pip install -r requirements.txt
```

### 2. 設定環境變數 (`.env`)
1. 複製 `.env.example` 並重新命名為 `.env`：

2. 開啟並編輯 `.env`，填入您的 API 金鑰

---

## 🚀 專案執行方式

### 使用 Command Line (命令列) 手動執行

請開啟 Command Prompt (cmd) 或 PowerShell，並依序執行以下指令：

#### Step 1. 切換至專案目錄
```cmd
cd your project path
```

#### Step 2. 啟用 Conda 虛擬環境
```cmd
conda activate your_enviroment_name 
```

#### Step 3. 執行 Streamlit 啟動服務
```cmd
streamlit run app.py
```
> 💡 *執行後，系統會自動在瀏覽器打開 Web GUI。*

---

## 🛠️ 主要功能指引

1. **拖曳上傳音訊**：支援 `mp3`, `wav`, `m4a`, `ogg` 格式。
2. **語音聽寫轉換**：點擊 **🚀 開始轉換文字稿**，即可藉由 Gemini 2.5 Flash 進行逐字稿轉換。
3. **下載逐字稿**：轉換完成後，點擊 **💾 一鍵下載逐字稿 (.txt)** 即可將文字檔存入本地。
4. **重新轉檔**：如需處理新檔案，點擊 **🔄 重新轉檔** 可一次清空先前的文字檔與上傳的檔案。
