# ResearchMate

### Research paper analysis, grounded in the source.

Upload a scientific paper, explore its key sections, and ask questions with answers linked to relevant passages.

[![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

## Live deployment

**[Launch ResearchMate](https://researchmate-01a8.onrender.com)** · [API documentation](https://researchmate-01a8.onrender.com/docs) · [Service health](https://researchmate-01a8.onrender.com/health)

## What it does

- Accepts PDF research papers and extracts text with page references.
- Finds relevant passages using lightweight BM25 keyword search.
- Uses Groq to answer questions and summarize papers from retrieved passages.
- Reviews generated answers for support in the paper and provides source passages.

> BM25 matches words in the question to words in the paper. It may miss relevant passages that use different terms or synonyms. Always verify important findings against the original paper.

## How it works

1. **Upload:** PyMuPDF extracts text and page numbers from the PDF.
2. **Index:** The text is split into chunks and ranked with BM25.
3. **Analyze:** The retriever supplies relevant chunks to the Groq-powered analyst.
4. **Review:** A critic checks the answer against the retrieved evidence.

## Run locally

**Requirements:** Python 3.11 and a [Groq API key](https://console.groq.com/keys).

```powershell
git clone https://github.com/7091arvind-Git/ResearchMate.git
cd ResearchMate
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Add your key to `.env`:

```ini
GROQ_API_KEY=your_groq_api_key
```

Start the server:

```powershell
uvicorn main:app --reload
```

Visit [localhost:8000](http://localhost:8000) to use the app, or [localhost:8000/docs](http://localhost:8000/docs) for the interactive API reference.

## API reference

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/health` | Check service availability |
| `POST` | `/api/process` | Upload a PDF in the multipart `file` field |
| `POST` | `/api/chat` | Ask a question using `document_id` and `question` |
| `POST` | `/api/summarize` | Summarize a paper using `document_id` |

Chat and summary requests require `GROQ_API_KEY`. The frontend and API are served from the same origin.

## Deployment

The repository includes a [`render.yaml`](render.yaml) Blueprint for Render. Configure `GROQ_API_KEY` in the service environment and never commit the key. Uploaded PDFs and in-memory document indexes do not persist across service restarts.

## Project structure

| Path | Description |
| --- | --- |
| `main.py` | FastAPI application and endpoints |
| `static/index.html` | Web interface |
| `agents/` | Retrieval, analysis, and review agents |
| `rag/` | PDF extraction, text chunking, and BM25 search |
| `config.py` | Application and environment configuration |

## License

Released under the [MIT License](LICENSE).
