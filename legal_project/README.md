# ⚖️ Smart Legal Document Analysis Platform

**A Local AI-Powered Legal Assistant built with Streamlit, LangChain, and Ollama.**

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28%2B-red)
![LangChain](https://img.shields.io/badge/LangChain-0.1%2B-green)
![Ollama](https://img.shields.io/badge/Ollama-Local%20LLM-orange)

## 🚀 Overview

The **Smart Legal Document Analysis Platform** is a privacy-focused tool designed to help legal professionals and individuals analyze complex contracts and legal documents. By running entirely locally on your machine, it ensures that sensitive legal data never leaves your computer.

It uses **Retrieval-Augmented Generation (RAG)** to answer questions based *only* on the documents you upload.

## ✨ Key Features

*   **🔒 Privacy First**: Runs 100% locally using **Ollama** (Mistral/Llama 2). No data is sent to the cloud.
*   **📄 Multi-Format Support**: Upload PDF and DOCX files.
*   **💬 Interactive Chat**: ChatGPT-like interface with session history.
*   **🧠 Smart Context**: Uses Vector Embeddings (ChromaDB) to find the exact clauses relevant to your question.
*   **🔐 Secure Authentication**: Built-in Login/Register system with hashed passwords.
*   **⚖️ Contract Comparison**: Compare two contracts side-by-side to find differences.
*   **📝 Clause Summarization**: Instantly simplify complex legal jargon.

## 🛠️ Tech Stack

*   **Frontend**: [Streamlit](https://streamlit.io/)
*   **LLM Orchestration**: [LangChain](https://www.langchain.com/)
*   **Local LLM**: [Ollama](https://ollama.ai/)
*   **Vector Database**: [ChromaDB](https://www.trychroma.com/)
*   **Database**: SQLite (for User Auth & Chat History)
*   **Embeddings**: `all-MiniLM-L6-v2` (via SentenceTransformers)

## ⚙️ Installation & Setup

### Prerequisites
1.  **Python 3.8+** installed.
2.  **Ollama** installed and running. [Download here](https://ollama.ai/).

### Step 1: Clone the Repository
```bash
git clone https://github.com/yourusername/smart-legal-analysis.git
cd smart-legal-analysis
```

### Step 2: Create a Virtual Environment
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Mac/Linux
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Pull the AI Model
Make sure Ollama is running, then pull the model (Mistral is recommended):
```bash
ollama pull mistral
```

## 🏃‍♂️ How to Run

1.  **Start Ollama**:
    ```bash
    ollama serve
    ```
2.  **Run the App**:
    ```bash
    streamlit run app.py
    ```
3.  **Login**:
    *   Register a new account on the first screen.
    *   Log in to access the dashboard.

## 📂 Project Structure

```
├── app.py                 # Main Streamlit Application
├── backend/
│   ├── auth.py            # User Authentication & DB Management
│   ├── chat_service.py    # Chat Session Logic
│   ├── chunker.py         # Smart Text Splitting
│   ├── embedder.py        # Vector Embeddings
│   ├── parser.py          # PDF/DOCX Text Extraction
│   ├── rag_pipeline.py    # RAG Logic & Prompt Engineering
│   └── vectordb.py        # ChromaDB Interactions
├── requirements.txt       # Python Dependencies
└── README.md              # Documentation
```
cd C:\Users\trimo\OneDrive\Desktop\legal_project\legal_project
.venv\Scripts\python.exe -m streamlit run app.py

## 🔮 Future Improvements
*   Support for more file types (CSV, PPTX).
*   Export chat history to PDF.
*   Cloud deployment options (AWS/GCP) for enterprise use.

## 🤝 Contributing
Contributions are welcome! Please fork the repository and submit a Pull Request.

## 📄 License
This project is licensed under the MIT License.
