"""
Smoke tests for VectorStoreManager retrieval.
These tests use a small synthetic index so no real data files are needed.
Run with: python -m pytest tests/test_retrieval.py -v
"""
import pytest
from src.vector_store import VectorStoreManager, MIN_RELEVANCE_THRESHOLD


MODEL = "sentence-transformers/all-MiniLM-L6-v2"

SAMPLE_CHUNKS = [
    "Article 21: No person shall be deprived of his life or personal liberty except according to procedure established by law.",
    "Article 19: All citizens shall have the right to freedom of speech and expression.",
    "BNS Section 303: Theft. Whoever, intending to take dishonestly any movable property out of the possession of any person without that person's consent, moves that property in order to such taking, is said to commit theft.",
    "BNS Section 101: Murder. Whoever causes death of another person with the intention of causing death commits murder.",
    "Article 14: The State shall not deny to any person equality before the law or the equal protection of the laws within the territory of India.",
]

SAMPLE_METADATA = [
    {"type": "constitution", "section_num": "21", "metadata": {"document": "Constitution of India", "type": "constitution"}},
    {"type": "constitution", "section_num": "19", "metadata": {"document": "Constitution of India", "type": "constitution"}},
    {"type": "bns", "section_num": "303", "metadata": {"document": "Bharatiya Nyaya Sanhita, 2023", "type": "bns"}},
    {"type": "bns", "section_num": "101", "metadata": {"document": "Bharatiya Nyaya Sanhita, 2023", "type": "bns"}},
    {"type": "constitution", "section_num": "14", "metadata": {"document": "Constitution of India", "type": "constitution"}},
]


@pytest.fixture(scope="module")
def store():
    vs = VectorStoreManager(MODEL)
    vs.create_index(SAMPLE_CHUNKS, SAMPLE_METADATA)
    return vs


class TestExactLookup:
    def test_article_21_exact(self, store):
        results = store.search("What is Article 21?", k=3)
        assert len(results) >= 1
        top_chunk, top_score, top_meta = results[0]
        assert top_meta["section_num"] == "21"
        assert top_meta["type"] == "constitution"
        assert top_score == 1.0  # Exact match always returns score 1.0

    def test_bns_section_303_exact(self, store):
        results = store.search("BNS Section 303 theft", k=3)
        assert len(results) >= 1
        top_chunk, top_score, top_meta = results[0]
        assert top_meta["section_num"] == "303"
        assert top_meta["type"] == "bns"

    def test_article_19_exact(self, store):
        results = store.search("Article 19 freedom of speech", k=3)
        assert len(results) >= 1
        assert results[0][2]["section_num"] == "19"


class TestDocTypeDisambiguation:
    def test_bns_section_90_does_not_return_constitution(self, store):
        """A BNS Section query should not return Constitution results as exact matches."""
        results = store.search("What is BNS Section 90?", k=3)
        for chunk, score, meta in results:
            if score == 1.0:
                assert meta["type"] == "bns", "Exact match for BNS query returned Constitution result"

    def test_article_query_does_not_return_bns_exact(self, store):
        results = store.search("What is Article 303?", k=3)
        for chunk, score, meta in results:
            if score == 1.0:
                assert meta["type"] == "constitution", "Exact match for Article query returned BNS result"


class TestSemanticSearch:
    def test_theft_query_returns_bns(self, store):
        results = store.search("Which section deals with theft?", k=3)
        assert len(results) >= 1
        types = [meta["type"] for _, _, meta in results]
        assert "bns" in types, "Theft query should return at least one BNS result"

    def test_freedom_of_speech_returns_constitution(self, store):
        results = store.search("freedom of speech", k=3)
        assert len(results) >= 1
        types = [meta["type"] for _, _, meta in results]
        assert "constitution" in types


class TestRelevanceThreshold:
    def test_nonsense_query_returns_no_exact_match(self, store):
        results = store.search("banana pizza moon rocket ship", k=3)
        # Should not return exact matches (score 1.0) for nonsense
        exact = [r for r in results if r[1] == 1.0]
        assert len(exact) == 0

    def test_threshold_constant_reasonable(self):
        assert 0.1 <= MIN_RELEVANCE_THRESHOLD <= 0.5
