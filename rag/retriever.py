import math

from config import TOP_K
from rag.vector_store import tokenize


def retrieve_documents(question, vector_store, top_k=TOP_K):
    chunks = vector_store["chunks"]
    query_terms = set(tokenize(question))
    if not chunks or not query_terms or top_k <= 0:
        return []

    term_frequencies = vector_store["term_frequencies"]
    document_frequencies = vector_store["document_frequencies"]
    document_lengths = vector_store["document_lengths"]
    average_document_length = vector_store["average_document_length"] or 1
    document_count = len(chunks)
    k1 = 1.5
    b = 0.75
    scored_chunks = []

    for index, frequencies in enumerate(term_frequencies):
        score = 0.0
        document_length = document_lengths[index]
        for term in query_terms:
            frequency = frequencies.get(term, 0)
            if not frequency:
                continue

            frequency_in_documents = document_frequencies[term]
            inverse_document_frequency = math.log(
                1
                + (document_count - frequency_in_documents + 0.5)
                / (frequency_in_documents + 0.5)
            )
            denominator = frequency + k1 * (
                1 - b + b * document_length / average_document_length
            )
            score += (
                inverse_document_frequency
                * frequency
                * (k1 + 1)
                / denominator
            )

        if score > 0:
            chunk_data = dict(chunks[index])
            chunk_data["score"] = score
            scored_chunks.append((score, chunk_data))

    scored_chunks.sort(key=lambda item: item[0], reverse=True)
    return [chunk for _, chunk in scored_chunks[:top_k]]
