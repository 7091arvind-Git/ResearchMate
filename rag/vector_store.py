import json
import os
from collections import Counter
import re

from config import VECTOR_STORE_DIR


_TOKEN_PATTERN = re.compile(r"\w+", re.UNICODE)


def tokenize(text):
    return _TOKEN_PATTERN.findall(text.casefold())


def create_vector_store(chunks):
    term_frequencies = []
    document_frequencies = Counter()
    document_lengths = []

    for chunk in chunks:
        terms = Counter(tokenize(chunk.get("text", "")))
        term_frequencies.append(terms)
        document_frequencies.update(terms.keys())
        document_lengths.append(sum(terms.values()))

    return {
        "chunks": chunks,
        "term_frequencies": term_frequencies,
        "document_frequencies": dict(document_frequencies),
        "document_lengths": document_lengths,
        "average_document_length": (
            sum(document_lengths) / len(document_lengths) if document_lengths else 0
        ),
    }


def save_vector_store(vector_store, folder_path=VECTOR_STORE_DIR):
    os.makedirs(folder_path, exist_ok=True)
    chunks_file = os.path.join(folder_path, "chunks.json")
    with open(chunks_file, "w", encoding="utf-8") as f:
        json.dump(vector_store["chunks"], f, ensure_ascii=False)


def load_vector_store(folder_path=VECTOR_STORE_DIR):
    chunks_file = os.path.join(folder_path, "chunks.json")
    if not os.path.exists(chunks_file):
        return None
    with open(chunks_file, "r", encoding="utf-8") as f:
        chunks = json.load(f)
    return create_vector_store(chunks)
