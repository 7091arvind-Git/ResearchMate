import os
from dotenv import load_dotenv

load_dotenv()


def get_api_key():
    try:
        import streamlit as st
        from streamlit.errors import StreamlitSecretNotFoundError
    except ImportError:
        return os.getenv("GROQ_API_KEY", "")

    try:
        return st.secrets["GROQ_API_KEY"]
    except (KeyError, StreamlitSecretNotFoundError):
        return os.getenv("GROQ_API_KEY", "")


GROQ_API_KEY = get_api_key()
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
GROQ_FALLBACK_MODELS = ["openai/gpt-oss-20b", "qwen/qwen3-32b"]
EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
)

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150
TOP_K = 4

UPLOAD_DIR = os.path.join("data", "uploads")
FAISS_INDEX_DIR = "faiss_index"
