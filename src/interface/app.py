import streamlit as st

st.set_page_config(
    page_title="Local AI Agent — MCP + RAG + Skills",
    page_icon="🤖",
    layout="wide",
)

from src.llm.ollama_client import OllamaClient
from src.rag.embeddings import EmbeddingModel
from src.rag.pipeline import RAGPipeline
from src.rag.vector_store import VectorStore
from src.skills.registry import SkillRegistry

st.title("Local AI Agent")
st.caption("MCP + RAG + Skills — 100% local, powered by RTX 3050")


@st.cache_resource
def init_components():
    vector_store = VectorStore()
    embedding_model = EmbeddingModel()
    rag_pipeline = RAGPipeline(vector_store, embedding_model)
    llm_client = OllamaClient()
    skill_registry = SkillRegistry()
    return rag_pipeline, llm_client, skill_registry


rag_pipeline, llm_client, skill_registry = init_components()

available_skills = {s["name"]: s["description"] for s in skill_registry.list_skills()}

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("Configuration")
    model = st.selectbox("Model", ["llama3.1:8b", "mistral:7b", "qwen2.5:7b"])
    if st.button("Apply Model"):
        llm_client.set_model(model)
        st.success(f"Switched to {model}")

    st.header("Document Ingestion")
    uploaded_files = st.file_uploader(
        "Upload documents for RAG",
        accept_multiple_files=True,
        type=["pdf", "txt", "md", "csv"],
    )
    if uploaded_files:
        for f in uploaded_files:
            path = f"data/documents/{f.name}"
            with open(path, "wb") as out:
                out.write(f.getbuffer())
            st.info(f"Uploaded {f.name}")

    if st.button("Ingest All Documents"):
        result = rag_pipeline.ingest_directory("data/documents")
        total = sum(len(v) for v in result.values())
        st.success(f"Ingested {total} chunks from {len(result)} files")

    st.header("Available Skills")
    for name, desc in available_skills.items():
        st.markdown(f"- **{name}**: {desc}")

    st.header("Statistics")
    st.metric("Vector Store", f"{rag_pipeline.vector_store.count()} chunks")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "sources" in msg:
            with st.expander("Sources"):
                for s in msg["sources"]:
                    st.markdown(f"- **{s['metadata']['source']}** (score: {s['score']:.2f})")
        if "skill_result" in msg:
            with st.expander("Skill Execution Result"):
                st.json(msg["skill_result"])

if prompt := st.chat_input("Ask me anything..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            rag_result = rag_pipeline.query(prompt)

            context = rag_result["context"] if rag_result["results"] else None
            sources = rag_result["results"]

            response = llm_client.chat(prompt, context=context)

        st.markdown(response)

        msg_data = {"role": "assistant", "content": response}
        if sources:
            msg_data["sources"] = sources
        st.session_state.messages.append(msg_data)

        if sources:
            with st.expander(f"Sources ({len(sources)} results)"):
                for s in sources:
                    st.markdown(
                        f"- **{s['metadata']['source']}** "
                        f"(score: {s['score']:.2f})"
                    )
                    st.caption(s["content"][:300] + "...")
