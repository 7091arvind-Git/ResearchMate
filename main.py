import logging
import shutil
from functools import lru_cache
from pathlib import Path
from threading import Lock
from typing import Any, BinaryIO, Optional
from uuid import UUID, uuid4

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

app = FastAPI(
    title="ResearchMate API",
    description="Analyze research papers with the ResearchMate agentic RAG pipeline.",
    version="1.0.0",
)

logger = logging.getLogger(__name__)
STATIC_DIR = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class ProcessResponse(BaseModel):
    document_id: UUID
    filename: str
    pages: int
    chunks: int
    message: str


class DocumentRequest(BaseModel):
    document_id: UUID


class AnalysisRequest(DocumentRequest):
    question: str = Field(min_length=1)


class SourceResponse(BaseModel):
    chunk_id: int
    text: str
    page: int
    score: Optional[float] = None


class AnalysisResponse(BaseModel):
    answer: str
    sources: list[SourceResponse]
    critic_status: str
    critic_feedback: str
    revised: bool
    initial_answer: str


documents: dict[UUID, dict[str, Any]] = {}
documents_lock = Lock()


@lru_cache(maxsize=1)
def _load_runtime_config():
    import config

    return config


@lru_cache(maxsize=1)
def _load_pdf_processing_components() -> tuple[type[Exception], Any, Any, Any]:
    import pymupdf

    from rag.pdf_loader import load_pdf
    from rag.text_splitter import split_text
    from rag.vector_store import create_vector_store

    return pymupdf.FileDataError, load_pdf, split_text, create_vector_store


@lru_cache(maxsize=1)
def _load_analysis_pipeline() -> tuple[Any, Any]:
    from pipeline import run_agentic_rag, summarize_paper

    return run_agentic_rag, summarize_paper


def _copy_upload(source: BinaryIO, destination: Path) -> bool:
    source.seek(0)
    with destination.open("wb") as target:
        shutil.copyfileobj(source, target)
    return destination.stat().st_size > 0


def _extract_pdf(
    path: Path, file_data_error: type[Exception], load_pdf: Any
) -> Optional[list[dict[str, Any]]]:
    try:
        return load_pdf(str(path))
    except file_data_error as error:
        logger.info("Could not extract PDF %s: %s", path.name, error)
        return None


def _delete_upload(path: Path) -> None:
    try:
        path.unlink(missing_ok=True)
    except OSError:
        logger.exception("Could not remove failed upload %s", path)


def _get_document(document_id: UUID) -> dict[str, Any]:
    with documents_lock:
        document = documents.get(document_id)
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found.")
    return document


def _check_api_key() -> None:
    if not _load_runtime_config().GROQ_API_KEY:
        raise HTTPException(
            status_code=503,
            detail="GROQ_API_KEY is not configured in the environment or .env file.",
        )


@app.get("/", include_in_schema=False)
async def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/process", response_model=ProcessResponse)
async def process_paper(file: UploadFile = File(...)) -> ProcessResponse:
    filename = (file.filename or "").replace("\\", "/").rsplit("/", 1)[-1]
    if not filename.lower().endswith(".pdf"):
        await file.close()
        raise HTTPException(status_code=415, detail="Upload a PDF file.")

    document_id = uuid4()
    upload_path = Path(_load_runtime_config().UPLOAD_DIR) / f"{document_id}.pdf"

    try:
        try:
            file_data_error, load_pdf, split_text, create_vector_store = (
                await run_in_threadpool(_load_pdf_processing_components)
            )
        except Exception as error:
            logger.exception("Could not load PDF processing components")
            raise HTTPException(
                status_code=500,
                detail="PDF processing components could not be loaded.",
            ) from error

        upload_path.parent.mkdir(parents=True, exist_ok=True)
        if not await run_in_threadpool(_copy_upload, file.file, upload_path):
            _delete_upload(upload_path)
            raise HTTPException(status_code=400, detail="The uploaded file is empty.")

        pages_data = await run_in_threadpool(
            _extract_pdf, upload_path, file_data_error, load_pdf
        )
        if pages_data is None:
            _delete_upload(upload_path)
            raise HTTPException(
                status_code=422,
                detail="The uploaded file could not be read as a PDF.",
            )

        if not pages_data:
            _delete_upload(upload_path)
            raise HTTPException(
                status_code=422,
                detail="No text could be extracted from this PDF.",
            )

        chunks = await run_in_threadpool(split_text, pages_data)
        logger.info(
            "Building search index for document %s (%d pages, %d chunks)",
            document_id,
            len(pages_data),
            len(chunks),
        )
        try:
            vector_store = await run_in_threadpool(create_vector_store, chunks)
        except Exception as error:
            _delete_upload(upload_path)
            logger.exception("Could not index PDF %s", document_id)
            raise HTTPException(
                status_code=500,
                detail="The PDF could not be indexed.",
            ) from error

        with documents_lock:
            documents[document_id] = {
                "filename": filename,
                "pages": len(pages_data),
                "chunks": len(chunks),
                "vector_store": vector_store,
            }

        logger.info("Indexed document %s successfully", document_id)
        return ProcessResponse(
            document_id=document_id,
            filename=filename,
            pages=len(pages_data),
            chunks=len(chunks),
            message="Paper successfully indexed.",
        )
    except HTTPException:
        raise
    except OSError as error:
        logger.exception("Could not store uploaded PDF %s", document_id)
        _delete_upload(upload_path)
        raise HTTPException(
            status_code=500,
            detail="The uploaded PDF could not be stored.",
        ) from error
    finally:
        await file.close()


@app.post("/api/chat", response_model=AnalysisResponse)
async def chat(request: AnalysisRequest) -> AnalysisResponse:
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=422, detail="Question must not be blank.")

    _check_api_key()
    document = _get_document(request.document_id)
    try:
        run_agentic_rag, _ = await run_in_threadpool(_load_analysis_pipeline)
        result = await run_in_threadpool(
            run_agentic_rag, question, document["vector_store"]
        )
        return AnalysisResponse(**result)
    except HTTPException:
        raise
    except Exception as error:
        logger.exception("Agentic analysis failed for document %s", request.document_id)
        raise HTTPException(
            status_code=500,
            detail="Analysis failed. Check the server logs for details.",
        ) from error


@app.post("/api/summarize", response_model=AnalysisResponse)
async def summarize(request: DocumentRequest) -> AnalysisResponse:
    _check_api_key()
    document = _get_document(request.document_id)
    try:
        _, summarize_paper = await run_in_threadpool(_load_analysis_pipeline)
        result = await run_in_threadpool(summarize_paper, document["vector_store"])
        return AnalysisResponse(**result)
    except HTTPException:
        raise
    except Exception as error:
        logger.exception("Paper summary failed for document %s", request.document_id)
        raise HTTPException(
            status_code=500,
            detail="Summary generation failed. Check the server logs for details.",
        ) from error
