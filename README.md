# ResearchMate – Agentic RAG for Research Paper Analysis

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://research-paper-analyzer7.streamlit.app/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

🚀 **Live Deployed App:** [https://research-paper-analyzer7.streamlit.app/](https://research-paper-analyzer7.streamlit.app/)

ResearchMate is a simple, Python-based Agentic Retrieval-Augmented Generation (RAG) project designed to analyze scientific research papers. 

Instead of relying on a single LLM prompt, ResearchMate uses an agentic workflow:
1. **Retriever Agent**: Finds relevant sections from the paper using FAISS vector search.
2. **Research Analyst Agent**: Generates an answer strictly from the retrieved context using Groq.
3. **Critic Agent**: Verifies whether the answer is supported by the paper and triggers a revision if unsupported claims are found.

---

## 🌐 Live Demo

You can try the application directly without installing anything or entering an API key:
👉 **[Open ResearchMate on Streamlit Cloud](https://research-paper-analyzer7.streamlit.app/)**

---

## Architecture Workflow

```
Research Paper (PDF)
        ↓
PyMuPDF Text Extraction
        ↓
Word-Boundary Chunking
        ↓
Local Sentence Transformers Embeddings
        ↓
FAISS Vector Store
        ↓
User Question
        ↓
Retriever Agent (Top-k chunks with page numbers)
        ↓
Research Analyst Agent (Grounded synthesis)
        ↓
Critic Agent (Factual verification)
        ↓
Final Answer + Sources (Streamlit UI)
```

---

## Tech Stack

- **Python**: Core programming language.
- **Streamlit**: Clean, interactive web interface.
- **Groq API**: The generation model is configured with `GROQ_MODEL` in `.env` (defaults to `openai/gpt-oss-120b`); `openai/gpt-oss-20b` is the fallback for rate limits and temporary model outages (HTTP 429/503).
- **Sentence Transformers**: Local `all-MiniLM-L6-v2` embeddings; the model downloads on first use and then runs locally.
- **FAISS**: Local vector database for fast similarity search.
- **PyMuPDF (`fitz`)**: Fast PDF text extraction preserving page provenance.
- **python-dotenv**: Environment variable management.

---

## Project Structure

```
research-paper-analyzer/
│
├── app.py                  # Streamlit user interface
├── config.py               # Configuration constants and models
├── pipeline.py             # Agentic RAG coordinator (Retriever -> Analyst -> Critic)
├── requirements.txt        # Project dependencies
├── .env.example            # Environment template
├── .gitignore              # Files ignored by git
├── LICENSE                 # MIT License
├── README.md               # Project documentation
│
├── agents/
│   ├── retriever_agent.py  # Retrieves relevant paper chunks
│   ├── analyst_agent.py    # Synthesizes answers and handles revisions
│   └── critic_agent.py     # Verifies factual grounding
│
├── rag/
│   ├── pdf_loader.py       # Extracts and normalizes text from PDF
│   ├── text_splitter.py    # Chunks text on clean word boundaries
│   ├── embeddings.py       # Local Sentence Transformers embeddings
│   ├── vector_store.py     # FAISS vector indexing
│   └── retriever.py        # Semantic similarity search
│
├── utils/
│   └── prompts.py          # Prompt templates for agents
│
└── data/
    └── uploads/            # Temporary storage for uploaded papers
```

---

## Local Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/7091arvind-Git/research-paper-analyzer.git
cd research-paper-analyzer
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Set Up API Key
Create a `.env` file from the example:
```bash
copy .env.example .env
```
Open `.env` and add your Groq API key:
```ini
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-120b
```

### 4. Run the Application
```bash
streamlit run app.py
```
Open your browser at `http://localhost:8501`.

---

## Deployment / Streamlit Secrets

The project is deployed on **Streamlit Community Cloud**:
- **App URL**: [https://research-paper-analyzer7.streamlit.app/](https://research-paper-analyzer7.streamlit.app/)
- The Groq API key is configured securely in **Streamlit Secrets** (`GROQ_API_KEY = "..."`).
- Users of the deployed application can immediately upload papers and ask questions without providing their own API key.

---

## License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.
