import uuid
from datetime import datetime
from typing import Optional

import chromadb
from chromadb.config import Settings


class VectorStore:
    def __init__(self, persist_directory: str = "data/chroma_db"):
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(anonymized_telemetry=False),
        )
        self.collection = self.client.get_or_create_collection(
            name="documents",
            metadata={"hnsw:space": "cosine"},
        )

    def add_documents(
        self, texts: list[str], embeddings: list[list[float]], source: str
    ):
        ids = [str(uuid.uuid4()) for _ in texts]
        metadatas = [
            {
                "source": source,
                "chunk_index": i,
                "timestamp": datetime.now().isoformat(),
            }
            for i in range(len(texts))
        ]
        self.collection.add(
            ids=ids, embeddings=embeddings, documents=texts, metadatas=metadatas
        )
        return ids

    def search(
        self,
        query_embedding: list[float],
        top_k: int = 5,
        score_threshold: Optional[float] = None,
    ) -> list[dict]:
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=["documents", "metadatas", "distances"],
        )

        items = []
        for i in range(len(results["ids"][0])):
            score = 1 - results["distances"][0][i]
            if score_threshold and score < score_threshold:
                continue
            items.append(
                {
                    "id": results["ids"][0][i],
                    "content": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "score": score,
                }
            )
        return items

    def delete_document(self, source: str):
        self.collection.delete(where={"source": source})

    def count(self) -> int:
        return self.collection.count()
