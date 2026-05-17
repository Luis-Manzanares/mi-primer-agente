# ⊙ Studio Investigator Pro (AI Agent)

![Studio Investigator Banner](https://via.placeholder.com/1200x400/1D1D1F/FFFFFF?text=Studio+Investigator+Pro+-+AI+Agent)

**Studio Investigator Pro** is an autonomous, high-performance AI Agent designed to conduct real-time strategic research, analyze local PDF documents, and synthesize insights using Groq's ultra-fast Llama 3.3 models. Built with a premium, Apple-inspired user interface in Streamlit, it bridges the gap between live web data and complex document analysis.

## ✨ Key Features

- **⚡ Blazing Fast AI Inference**: Powered by the Groq API (Llama-3.3-70b-versatile, Mixtral-8x7b) for near-instantaneous streaming responses.
- **🌐 Real-Time Web Search (RAG)**: Integrates `duckduckgo_search` to fetch the latest internet data, avoiding model hallucination and keeping insights fresh.
- **📄 Secure PDF Extraction**: Reads and parses local PDF documents intelligently, enabling the agent to synthesize your private context with global trends.
- **💻 Premium UI/UX**: Custom CSS injects a sophisticated "Space Grey Pro" aesthetic, complete with hover animations, responsive containers, and real-time text streaming.
- **💾 Session Memory & History**: Built-in state management allows you to browse past reports and download any strategic analysis directly as a Markdown (`.md`) file.

## 🛠️ Technology Stack

- **Frontend**: [Streamlit](https://streamlit.io/) (with custom CSS injections)
- **AI Engine**: [Groq API](https://groq.com/) (Llama 3.3 / Mixtral)
- **Web Scraping**: DuckDuckGo Search (`duckduckgo_search`)
- **Document Processing**: `pypdf`
- **Environment**: Python 3.10+, `python-dotenv`

## 🚀 Quick Start

### 1. Clone the repository
```bash
git clone https://github.com/Luis-Manzanares/mi-primer-agente.git
cd mi-primer-agente
```

### 2. Set up your Virtual Environment (Optional but recommended)
```bash
python -m venv venv
source venv/bin/activate  # On Windows use: venv\\Scripts\\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the root directory and add your Groq API key:
```env
GROQ_API_KEY=your_groq_api_key_here
```
*(You can get a free API key at [console.groq.com](https://console.groq.com/))*

### 5. Run the Application
```bash
streamlit run main.py
```

## 📸 Screenshots

*(Add your application screenshots here! For best results, take a screenshot of the login screen and another one showing the AI streaming a live report).*

---

### 👨‍💻 About the Author
Developed by **Luis Manzanares** - Full Stack & AI Developer.
[GitHub](https://github.com/Luis-Manzanares) | Upwork Ready
