from functools import lru_cache

import config


@lru_cache(maxsize=1)
def _get_model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(config.EMBEDDING_MODEL)


def get_embedding(text):
    return _get_model().encode(text, convert_to_numpy=True).tolist()


def get_embeddings_batch(texts, batch_size=25):
    if not texts:
        return []
    return _get_model().encode(
        texts,
        batch_size=batch_size,
        convert_to_numpy=True,
        show_progress_bar=False,
    ).tolist()
