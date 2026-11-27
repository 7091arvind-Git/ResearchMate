import os
from dotenv import load_dotenv

load_dotenv()


GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
GROQ_FALLBACK_MODELS = ["openai/gpt-oss-20b"]

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150
TOP_K = 4
VECTOR_STORE_DIR = "vector_store"

UPLOAD_DIR = os.path.join("data", "uploads")
