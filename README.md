# ResearchMate

ResearchMate helps you explore scientific papers. Upload a PDF, ask questions, and get answers grounded in the paper with cited passages.

**Live app:** [researchmate-01a8.onrender.com](https://researchmate-01a8.onrender.com)

## How it works

1. Extracts text and page numbers from a PDF.
2. Splits the text into sections and ranks relevant sections with BM25 keyword search.
3. Uses Groq to draft an answer from those sections.
4. Reviews the answer for support in the paper and revises it when needed.

BM25 is lightweight keyword search; it may not find relevant passages that use different words or synonyms.

## Run locally

You need Python 3.11 and a Groq API key.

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

Start the app from the project directory:

```powershell
uvicorn main:app --reload
```

Open [http://localhost:8000](http://localhost:8000). Interactive API docs are at [http://localhost:8000/docs](http://localhost:8000/docs).

## API

| Endpoint | Purpose |
| --- | --- |
| `GET /health` | Check that the service is running |
| `POST /api/process` | Upload a PDF using the multipart field `file` |
| `POST /api/chat` | Ask a question with `document_id` and `question` |
| `POST /api/summarize` | Summarize a paper using `document_id` |

Chat and summary endpoints require `GROQ_API_KEY`. The app serves the frontend and API from the same origin.

## Deploy

The project includes a [`render.yaml`](render.yaml) Blueprint for Render. Set `GROQ_API_KEY` in the Render environment settings; do not commit it to the repository.

On Render's Free plan, the service may take a little time to wake after inactivity. Uploaded files and in-memory document indexes are temporary, so re-upload papers after a restart, redeploy, or spin-down.

## Project layout

- `main.py` — FastAPI app and API endpoints
- `static/index.html` — web interface
- `agents/` — retrieval, answer, and review agents
- `rag/` — PDF extraction, chunking, and BM25 search
- `config.py` — environment and application settings

## License

This project is licensed under the [MIT License](LICENSE).
