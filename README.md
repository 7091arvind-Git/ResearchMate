# ResearchMate – Agentic Research Paper Analysis

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

ResearchMate is an agentic Retrieval-Augmented Generation (RAG) application for analyzing scientific research papers. The FastAPI backend serves a same-origin web interface and REST API.

Instead of relying on a single LLM prompt, ResearchMate uses an agentic workflow:
1. **Retriever Agent**: Finds relevant sections from the paper using FAISS vector search.
2. **Research Analyst Agent**: Generates an answer strictly from the retrieved context using Groq.
3. **Critic Agent**: Verifies whether the answer is supported by the paper and triggers a revision if unsupported claims are found.

---

## Web application

The web interface is served by FastAPI at `http://localhost:8000`. The frontend and API use the same origin.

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
Final Answer + Sources (FastAPI web interface)
```

---

## Tech Stack

- **Python**: Core programming language.
- **FastAPI**: REST API and same-origin static web interface.
- **Frontend**: Vanilla JavaScript, responsive CSS, Tailwind CSS CDN, and Inter.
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
├── main.py                 # FastAPI backend
├── config.py               # Environment-based configuration
├── pipeline.py             # Agentic RAG coordinator (Retriever -> Analyst -> Critic)
├── requirements.txt        # Project dependencies
├── static/
│   └── index.html           # FastAPI-served interface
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
    └── uploads/            # Uploaded PDF files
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

### 4. Run the FastAPI Backend
```bash
uvicorn main:app --reload
```
Open `http://localhost:8000` for the web interface or `http://localhost:8000/docs` for interactive API documentation. Run the command from the project root so `python-dotenv` can load the local `.env` file.

## API

- `POST /api/process` — upload a PDF as the `file` multipart field. Returns `document_id`, `filename`, page count, chunk count, and a status message.
- `POST /api/chat` — analyze a paper. JSON body: `{"document_id": "<id>", "question": "..."}`.
- `POST /api/summarize` — generate an executive summary. JSON body: `{"document_id": "<id>"}`.
- `GET /api/health` — returns `{"status": "ok"}` when the service is running.

Chat and summary responses contain `answer`, `sources`, `critic_status`, `critic_feedback`, `revised`, and `initial_answer`. Each source includes its page, chunk ID, text, and retrieval score.

Invalid uploads and requests return an appropriate HTTP error. Chat and summary require `GROQ_API_KEY`; configure it in `.env` for local development or as an environment variable in your host.

---

## Deployment Configuration

The FastAPI backend reads `GROQ_API_KEY` from the process environment; `python-dotenv` loads it from `.env` for local development. Set `GROQ_API_KEY` as an environment variable in your hosting platform, and do not commit `.env`.

Uploaded PDFs are stored in `data/uploads/`. The indexed vector stores and document IDs are held in the FastAPI process memory, so they are lost when the process restarts. For this version, run a single worker; durable or multi-worker deployment needs shared persistent storage for the indexes.

---

## License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.
