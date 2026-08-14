import os
import pickle
import re
from typing import Dict, List, Optional, Tuple

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer


# Minimum combined relevance score to include a result in the evidence set.
MIN_RELEVANCE_THRESHOLD = 0.25


class VectorStoreManager:
    """Hybrid FAISS retrieval: semantic similarity + lexical boosting + doc-type-aware exact match."""

    def __init__(self, model_name: str):
        self.model_name = model_name
        self.model: Optional[SentenceTransformer] = None
        self.index: Optional[faiss.Index] = None
        self.chunks: List[str] = []
        self.metadata: List[dict] = []
        self._model_cache: dict = {}

    def _load_model(self) -> SentenceTransformer:
        """Load (or return cached) SentenceTransformer model."""
        if self.model_name not in self._model_cache:
            self._model_cache[self.model_name] = SentenceTransformer(self.model_name)
        return self._model_cache[self.model_name]

    def load_model(self) -> None:
        if self.model is None:
            self.model = self._load_model()

    def create_index(self, chunks: List[str], metadata: List[dict]) -> None:
        self.chunks = chunks
        self.metadata = metadata
        self.load_model()

        if not chunks:
            raise ValueError("No legal documents were loaded — cannot create FAISS index.")

        assert self.model is not None
        embeddings = self.model.encode(
            chunks,
            batch_size=64,
            show_progress_bar=False,
            normalize_embeddings=True,
        ).astype("float32")

        # Inner product on normalized vectors == cosine similarity.
        self.index = faiss.IndexFlatIP(embeddings.shape[1])
        self.index.add(embeddings)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _tokens(text: str) -> set:
        return {
            token
            for token in re.findall(r"[a-zA-Z0-9]+", text.lower())
            if len(token) > 2
        }

    def _lexical_score(self, query: str, text: str) -> float:
        q = self._tokens(query)
        d = self._tokens(text)
        if not q or not d:
            return 0.0
        return len(q & d) / max(1, len(q))

    def _detect_exact_identifier(self, query: str) -> Tuple[Optional[str], Optional[str]]:
        """
        Return (doc_type_hint, number) if query contains an exact legal identifier.

        Examples:
            "BNS Section 303"  → ("bns", "303")
            "Article 21"       → ("constitution", "21")
            "Section 90"       → (None, "90")   ← ambiguous, no type hint
        """
        q = query.lower()

        # Explicit BNS prefix — highest specificity.
        bns_explicit = re.search(
            r"\b(?:bns|bharatiya\s+nyaya\s+sanhita)\s+(?:section|sec\.?)\s*(\d+[a-z]?)\b", q
        )
        if bns_explicit:
            return "bns", bns_explicit.group(1).lower()

        # Explicit Constitution prefix.
        const_explicit = re.search(
            r"\b(?:constitution|indian\s+constitution)\s+(?:article|art\.?)\s*(\d+[a-z]?)\b", q
        )
        if const_explicit:
            return "constitution", const_explicit.group(1).lower()

        # "Article N" without prefix → Constitution.
        article_match = re.search(r"\b(?:article|art\.?)\s*(\d+[a-z]?)\b", q)
        if article_match:
            return "constitution", article_match.group(1).lower()

        # "Section N" without prefix → ambiguous, no type filter.
        section_match = re.search(r"\b(?:section|sec\.?)\s*(\d+[a-z]?)\b", q)
        if section_match:
            return None, section_match.group(1).lower()

        return None, None

    def _metadata_matches(
        self,
        number: str,
        meta: dict,
        type_hint: Optional[str],
    ) -> bool:
        stored = str(meta.get("section_num", "")).strip().lower()
        if stored != number:
            return False
        if type_hint is not None and meta.get("type") != type_hint:
            return False
        return True

    # ------------------------------------------------------------------
    # Public search API
    # ------------------------------------------------------------------

    def search(
        self,
        query: str,
        k: int = 6,
        candidate_k: int = 30,
    ) -> List[Tuple[str, float, dict]]:
        """
        Return up to k results as (chunk_text, combined_score, metadata) tuples.

        Strategy:
          1. Exact identifier detection — if found, return exact match(es) with score 1.0.
          2. Hybrid: semantic (FAISS cosine) * 0.78 + lexical * 0.22.
          3. Apply minimum relevance threshold to remove low-quality evidence.
        """
        if self.index is None or not self.chunks:
            return []

        self.load_model()
        assert self.model is not None

        type_hint, number = self._detect_exact_identifier(query)

        if number is not None:
            exact = [
                (self.chunks[i], 1.0, self.metadata[i])
                for i in range(len(self.chunks))
                if self._metadata_matches(number, self.metadata[i], type_hint)
            ]
            if exact:
                return exact[:k]

        # Semantic + lexical hybrid search.
        query_embedding = self.model.encode(
            [query], normalize_embeddings=True
        ).astype("float32")

        n = min(candidate_k, len(self.chunks))
        scores, indices = self.index.search(query_embedding, n)

        ranked = []
        for semantic, idx in zip(scores[0], indices[0]):
            if idx < 0 or idx >= len(self.chunks):
                continue
            lexical = self._lexical_score(query, self.chunks[idx])
            combined = (0.78 * float(semantic)) + (0.22 * lexical)
            if combined >= MIN_RELEVANCE_THRESHOLD:
                ranked.append((combined, float(semantic), self.chunks[idx], self.metadata[idx]))

        ranked.sort(key=lambda x: x[0], reverse=True)

        return [
            (chunk, combined_score, meta)
            for combined_score, _, chunk, meta in ranked[:k]
        ]

    # ------------------------------------------------------------------
    # Persistence helpers
    # ------------------------------------------------------------------

    def save(self, path: str = "models/vector_store") -> None:
        if self.index is None:
            raise ValueError("Cannot save an empty index.")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        faiss.write_index(self.index, f"{path}.faiss")
        with open(f"{path}.pkl", "wb") as f:
            pickle.dump(
                {
                    "chunks": self.chunks,
                    "metadata": self.metadata,
                    "model_name": self.model_name,
                },
                f,
            )

    def load(self, path: str = "models/vector_store") -> bool:
        try:
            if not os.path.exists(f"{path}.faiss") or not os.path.exists(f"{path}.pkl"):
                return False
            self.index = faiss.read_index(f"{path}.faiss")
            with open(f"{path}.pkl", "rb") as f:
                data = pickle.load(f)
            self.chunks = data["chunks"]
            self.metadata = data["metadata"]
            self.model_name = data["model_name"]
            return True
        except Exception:
            return False
