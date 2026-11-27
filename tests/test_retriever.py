import tempfile
import unittest
from pathlib import Path

from rag.retriever import retrieve_documents
from rag.vector_store import create_vector_store, load_vector_store, save_vector_store


class BM25RetrieverTests(unittest.TestCase):
    def setUp(self):
        self.chunks = [
            {
                "chunk_id": 1,
                "page": 1,
                "text": "Cancer treatment improves outcomes for patients with cancer.",
            },
            {
                "chunk_id": 2,
                "page": 2,
                "text": "Climate observations describe annual rainfall patterns.",
            },
            {
                "chunk_id": 3,
                "page": 3,
                "text": "Cancer treatment decisions depend on patient response.",
            },
        ]
        self.vector_store = create_vector_store(self.chunks)

    def test_ranks_matching_chunks_and_preserves_source_fields(self):
        results = retrieve_documents("cancer treatment", self.vector_store, top_k=2)

        self.assertEqual([chunk["chunk_id"] for chunk in results], [1, 3])
        self.assertEqual(results[0]["page"], 1)
        self.assertGreater(results[0]["score"], 0)

    def test_returns_empty_for_unmatched_query(self):
        self.assertEqual(
            retrieve_documents("astronomy telescope", self.vector_store),
            [],
        )

    def test_saved_chunks_rebuild_the_search_index(self):
        with tempfile.TemporaryDirectory() as directory:
            save_vector_store(self.vector_store, directory)
            restored = load_vector_store(directory)

        self.assertIsNotNone(restored)
        results = retrieve_documents("rainfall", restored)
        self.assertEqual([chunk["chunk_id"] for chunk in results], [2])


if __name__ == "__main__":
    unittest.main()
