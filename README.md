# ResearchMate — Agentic RAG for Research Papers

ResearchMate turns research papers into source-grounded answers and summaries. Upload a PDF, ask a question, and review the passages used to generate the response.

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Render-46E3B7?logo=render&logoColor=white)](https://researchmate-01a8.onrender.com)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Groq API](https://img.shields.io/badge/LLM-Groq%20API-F55036?logo=groq&logoColor=white)](https://console.groq.com/)
[![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://www.python.org/)

**Live application:** [researchmate-01a8.onrender.com](https://researchmate-01a8.onrender.com) · [API docs](https://researchmate-01a8.onrender.com/docs) · [Health check](https://researchmate-01a8.onrender.com/health)

## Overview and key features

- **PDF ingestion:** Extracts text and page numbers from uploaded research papers with PyMuPDF.
- **Sparse retrieval:** Uses BM25 to rank up to four relevant text chunks for a question.
- **Agentic answer workflow:** Routes each question through retrieval, Groq-powered answer synthesis, and a critic that checks relevance and evidence support. The analyst revises answers when the critic finds unsupported claims.
- **Paper summaries:** Runs a structured summary prompt covering objectives, methodology, results, limitations, and future work.
- **Multiple papers:** Each upload receives its own `document_id` and can be analyzed independently. A request is scoped to one paper; cross-paper comparison is not currently supported.
- **Responsive interface:** Single-origin web UI with drag-and-drop PDF upload, source passages, and a persistent dark/light theme toggle.
- **Low-resource indexing:** BM25 indexing requires no neural embedding download or model service.

## System architecture

```text
PDF INGESTION

[Browser UI] -- PDF --> [FastAPI /api/process]
                              |
                              v
                   [PyMuPDF text + page extraction]
                              |
                              v
                    [Page-aware text chunking]
                              |
                              v
                      [BM25 sparse index]
                              |
                              v
                 [In-memory document registry]
                    (document_id -> index)

QUESTION OR SUMMARY

[Browser UI] -- question + document_id --> [FastAPI /api/chat or /api/summarize]
                                                   |
                                                   v
                                      [BM25 retriever: top 4 chunks]
                                                   |
                                                   v
                                        [Groq analyst: synthesis]
                                                   |
                                                   v
                                      [Groq critic: relevance/support]
                                          |                    |
                                      SUPPORTED          NEEDS_REVISION
                                          |                    |
                                          |          [Groq analyst revision]
                                          +----------+---------+
                                                     |
                                                     v
                                 [Answer + review status + page sources]
                                                     |
                                                     v
                                               [Browser UI]
```

### Why BM25 instead of neural embeddings?

The Render Free service is limited to 512 MB of memory. Loading a local neural embedding stack would add substantial memory use and model downloads to the indexing path. BM25 is a lightweight, deterministic sparse-ranking method that avoids those costs.

BM25 can provide precise matches when a question uses the same academic jargon, acronyms, or literal formula tokens as the paper. It searches extracted text; it does not parse equations or understand mathematical meaning, and it may miss synonyms or paraphrases. The agent route is fixed (retriever, analyst, critic); there is no separate query-intent router. The critic grades the answer against the question and retrieved context rather than independently grading each retrieved chunk.

## Tech stack and repository structure

### Dependencies

Runtime libraries listed in [`requirements.txt`](requirements.txt):

| Library | Purpose |
| --- | --- |
| `fastapi>=0.115.0` | REST API and application server |
| `uvicorn[standard]>=0.30.0` | ASGI server |
| `python-multipart>=0.0.9` | Multipart PDF uploads |
| `groq>=0.11.0` | Analyst and critic LLM calls |
| `pymupdf>=1.25.0` | PDF text and page extraction |
| `python-dotenv>=1.0.0` | Local `.env` configuration |

The frontend is embedded in `static/index.html` and uses vanilla JavaScript, responsive CSS, Tailwind CSS via CDN, and the Inter font.

### Folder structure

```text
ResearchMate/
├── .env.example               # Environment variable template
├── .gitignore                 # Ignored local files and secrets
├── LICENSE                    # MIT license
├── README.md                  # Project documentation
├── config.py                  # Runtime configuration
├── agents/
│   ├── analyst_agent.py       # Groq answer generation and revision
│   ├── critic_agent.py        # Evidence-support review
│   └── retriever_agent.py     # Retrieval agent entry point
├── data/
│   └── uploads/
│       └── .gitkeep           # Keeps the upload directory in the repository
├── rag/
│   ├── pdf_loader.py          # PDF text extraction and cleanup
│   ├── retriever.py           # BM25 scoring and top-k retrieval
│   ├── text_splitter.py       # Page-aware text chunking
│   └── vector_store.py        # Sparse index creation and persistence
├── static/
│   └── index.html             # Frontend application
├── tests/
│   └── test_retriever.py      # BM25 retrieval tests
├── utils/
│   └── prompts.py             # Analyst, critic, and summary prompts
├── main.py                    # FastAPI app and API routes
├── pipeline.py                # Retriever -> analyst -> critic workflow
├── render.yaml                # Render Blueprint
└── requirements.txt           # Python dependencies
```

## Local setup and installation

**Requirements:** Python 3.11 and a [Groq API key](https://console.groq.com/keys).

1. Clone the repository and create a virtual environment:

   ```powershell
   git clone https://github.com/7091arvind-Git/ResearchMate.git
   cd ResearchMate
   py -3.11 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   On macOS or Linux, activate the environment with:

   ```bash
   source .venv/bin/activate
   ```

2. Install dependencies and create your local environment file:

   ```bash
   python -m pip install -r requirements.txt
   ```

   In PowerShell, run `Copy-Item .env.example .env`. On macOS or Linux, run `cp .env.example .env`.

3. Set `GROQ_API_KEY` in `.env`. `GROQ_MODEL` is optional; it defaults to `openai/gpt-oss-120b`. The configured fallback is `openai/gpt-oss-20b` for Groq rate limits or temporary service errors.

4. Start the server from the repository root:

   ```bash
   uvicorn main:app --reload
   ```

Open [http://localhost:8000](http://localhost:8000) for the application and [http://localhost:8000/docs](http://localhost:8000/docs) for FastAPI's interactive API documentation.

## API endpoints reference

| Method | Path | Request | Response |
| --- | --- | --- | --- |
| `GET` | `/` | No body | Serves `static/index.html` |
| `GET` | `/health` | No body | `{"status":"ok"}` |
| `GET` | `/api/health` | No body | `{"status":"ok"}`; alias for `/health` |
| `GET` | `/static/{path}` | Static asset path | Requested file from `static/` |
| `POST` | `/api/process` | `multipart/form-data` with a PDF in field `file` | `document_id` (UUID), `filename`, `pages`, `chunks`, and `message` |
| `POST` | `/api/chat` | JSON: `document_id` (UUID), `question` (non-empty string) | Analysis response described below |
| `POST` | `/api/summarize` | JSON: `document_id` (UUID) | Analysis response described below |

The chat and summary response contains `answer`, `sources`, `critic_status`, `critic_feedback`, `revised`, and `initial_answer`. Each source includes `chunk_id`, `text`, `page`, and its BM25 `score`. The critic status is `SUPPORTED`, `NEEDS_REVISION`, or `NOT_EVALUATED`.

Chat and summary requests require `GROQ_API_KEY`. Errors use standard HTTP status codes: for example, `404` for an unknown document, `415` for a non-PDF upload, `422` for unreadable or text-free PDFs, and `503` when the Groq key is missing.

FastAPI also provides `/openapi.json`; its interactive documentation is available at `/docs`.

## Cloud deployment on Render

The repository includes a [`render.yaml`](render.yaml) Blueprint configured with:

- Python runtime pinned to `3.11.11`
- `pip install -r requirements.txt` as the build command
- Uvicorn bound to Render's `$PORT`
- `/health` as the deployment health check
- `GROQ_API_KEY` supplied as a secret environment variable

To deploy, create a Blueprint in the [Render Dashboard](https://dashboard.render.com/), connect `7091arvind-Git/ResearchMate` on the `main` branch, and provide `GROQ_API_KEY` in the Render environment settings. Do not commit the key.

The Free service may spin down after inactivity; its first request after idle can take 50 seconds or longer to wake. Uploaded files and document indexes are temporary: the index is held in process memory, so papers must be uploaded again after a restart, redeploy, or spin-down.

## License

Released under the [MIT License](LICENSE).
