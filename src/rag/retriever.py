from typing import Optional

from src.rag.embeddings import EmbeddingModel
from src.rag.vector_store import VectorStore


class Retriever:
    def __init__(
        self,
        vector_store: VectorStore,
        embedding_model: EmbeddingModel,
        top_k: int = 5,
        score_threshold: float = 0.5,
    ):
        self.vector_store = vector_store
        self.embedding_model = embedding_model
        self.top_k = top_k
        self.score_threshold = score_threshold

    def retrieve(self, query: str) -> list[dict]:
        query_embedding = self.embedding_model.encode_query(query)
        results = self.vector_store.search(
            query_embedding,
            top_k=self.top_k,
            score_threshold=self.score_threshold,
        )
        return results

    def format_context(self, results: list[dict]) -> str:
        if not results:
            return ""
        sections = []
        for i, r in enumerate(results, 1):
            sections.append(
                f"[Source {i}] (score: {r['score']:.2f})\n{r['content']}\n"
            )
        return "\n---\n".join(sections)
