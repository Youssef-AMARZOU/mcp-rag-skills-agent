from pathlib import Path

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader,
    UnstructuredMarkdownLoader,
)

from src.rag.embeddings import EmbeddingModel
from src.rag.retriever import Retriever
from src.rag.vector_store import VectorStore


class RAGPipeline:
    SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md", ".html", ".docx"}

    def __init__(
        self,
        vector_store: VectorStore,
        embedding_model: EmbeddingModel,
        chunk_size: int = 512,
        chunk_overlap: int = 64,
    ):
        self.vector_store = vector_store
        self.embedding_model = embedding_model
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""],
        )
        self.retriever = Retriever(vector_store, embedding_model)

    def ingest_file(self, file_path: str) -> list[str]:
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        ext = path.suffix.lower()
        if ext == ".pdf":
            loader = PyPDFLoader(str(path))
        elif ext == ".txt":
            loader = TextLoader(str(path), encoding="utf-8")
        elif ext == ".md":
            loader = UnstructuredMarkdownLoader(str(path))
        elif ext == ".docx":
            from langchain_community.document_loaders import Docx2txtLoader

            loader = Docx2txtLoader(str(path))
        else:
            raise ValueError(f"Unsupported file type: {ext}")

        docs = loader.load()
        chunks = self.text_splitter.split_documents(docs)
        texts = [chunk.page_content for chunk in chunks]
        embeddings = self.embedding_model.encode(texts)

        return self.vector_store.add_documents(texts, embeddings, str(path))

    def ingest_directory(self, directory: str) -> dict[str, list[str]]:
        path = Path(directory)
        if not path.is_dir():
            raise NotADirectoryError(f"Directory not found: {directory}")

        results = {}
        for file_path in path.rglob("*"):
            if file_path.suffix.lower() in self.SUPPORTED_EXTENSIONS:
                try:
                    ids = self.ingest_file(str(file_path))
                    results[str(file_path)] = ids
                except Exception as e:
                    print(f"Failed to ingest {file_path}: {e}")
        return results

    def query(self, query: str) -> dict:
        results = self.retriever.retrieve(query)
        context = self.retriever.format_context(results)
        return {"results": results, "context": context}
