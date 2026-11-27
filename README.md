# ResearchMate

ResearchMate is a web application for exploring research papers with AI. Upload a PDF, ask questions in natural language, or request a paper overview. Responses are grounded in retrieved passages and include page references so you can follow up in the source.

## Try ResearchMate

- **Application:** [researchmate-01a8.onrender.com](https://researchmate-01a8.onrender.com)
- **API documentation:** [researchmate-01a8.onrender.com/docs](https://researchmate-01a8.onrender.com/docs)
- **Health status:** [researchmate-01a8.onrender.com/health](https://researchmate-01a8.onrender.com/health)

## Features

- Upload and process PDF research papers.
- Ask questions about an uploaded paper and receive answers based on relevant passages.
- Generate an overview of a paper.
- Review source excerpts with page numbers alongside each answer.
- Evaluate generated answers for relevance and evidence support, with revision when needed.
- Use a responsive interface with a persistent dark/light theme.

## How it works

1. **Extract:** PyMuPDF extracts text from each page of the uploaded PDF.
2. **Prepare:** The text is split into page-aware overlapping chunks.
3. **Retrieve:** BM25 ranks the chunks most relevant to a question.
4. **Analyze:** The analyst uses the retrieved passages to draft a response.
5. **Review:** The critic checks the response against the question and passages. If it identifies a need for revision, the analyst produces a revised response.
6. **Reference:** The application returns the answer together with source passages and page numbers.

## Technology

- **Backend:** Python 3.11, FastAPI, and Uvicorn
- **PDF processing:** PyMuPDF
- **Retrieval:** BM25 sparse ranking
- **Language model:** Groq API
- **Frontend:** HTML, CSS, and vanilla JavaScript

## Run locally

### Requirements

- Python 3.11
- A [Groq API key](https://console.groq.com/keys)

### Setup

Clone the repository and create a virtual environment:

```powershell
git clone https://github.com/7091arvind-Git/ResearchMate.git
cd ResearchMate
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Set the API key in the current PowerShell session and start the application:

```powershell
$env:GROQ_API_KEY = "your_groq_api_key"
uvicorn main:app --reload
```

On macOS or Linux, activate the environment and set the key with:

```bash
source .venv/bin/activate
export GROQ_API_KEY="your_groq_api_key"
uvicorn main:app --reload
```

Open [localhost:8000](http://localhost:8000) to use the application. The local interactive API reference is available at [localhost:8000/docs](http://localhost:8000/docs).

`GROQ_MODEL` is an optional environment variable. If it is not set, ResearchMate uses `openai/gpt-oss-120b`; `openai/gpt-oss-20b` is configured as a fallback for rate limits or temporary service errors.

## API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/` | Serves the web application |
| `GET` | `/health` | Returns application health status |
| `POST` | `/api/process` | Accepts a PDF upload and returns its document ID and processing details |
| `POST` | `/api/chat` | Answers a question about a document |
| `POST` | `/api/summarize` | Generates an overview of a document |

For `/api/chat`, send a JSON body containing `document_id` and `question`. For `/api/summarize`, send `document_id`. Both analysis endpoints return an `answer`, source passages, and critic review metadata. See `/docs` for request and response schemas.

## Project structure

```text
ResearchMate/
├── agents/              # Retrieval, analysis, and critic agents
├── rag/                 # PDF extraction, chunking, and BM25 retrieval
├── static/              # Web application
├── tests/               # Automated tests
├── utils/               # Prompt templates
├── config.py            # Runtime configuration
├── main.py              # FastAPI application and endpoints
├── pipeline.py          # Retrieval and analysis workflow
└── requirements.txt     # Python dependencies
```

## Run tests

```bash
python -m unittest discover -s tests -v
```

## License

ResearchMate is released under the [MIT License](LICENSE).
