# Project Execution Plan

## Timeline: 12 Weeks (3 Months)

### Phase 1: Foundation (Weeks 1-3)
**Goal**: Working LLM client + basic RAG + minimal UI

#### Week 1 — Environment Setup
- [ ] Install Python 3.11+
- [ ] Install Ollama from https://ollama.com
- [ ] Pull models: `ollama pull llama3.1:8b`, `ollama pull mistral:7b`
- [ ] Create venv: `python -m venv .venv`
- [ ] Install base requirements
- [ ] Verify CUDA: `ollama run llama3.1:8b "test"`

#### Week 2 — LLM Client + RAG Pipeline
- [ ] Implement `src/llm/ollama_client.py`
  - [ ] Basic chat completion
  - [ ] Streaming support
  - [ ] Error handling
- [ ] Implement `src/rag/embeddings.py` (sentence-transformers)
- [ ] Implement `src/rag/vector_store.py` (ChromaDB)
- [ ] Implement `src/rag/retriever.py` (top-k search)
- [ ] Implement document ingestion pipeline
- [ ] Test: "query → retrieve → generate" cycle

#### Week 3 — Basic UI + Integration
- [ ] Implement `src/interface/app.py` (Streamlit)
  - [ ] Chat interface with history
  - [ ] Document upload
  - [ ] Source citations display
- [ ] Wire LLM + RAG into UI
- [ ] Write unit tests for RAG pipeline
- [ ] Performance benchmark (latency, VRAM)

### Phase 2: MCP + Skills (Weeks 4-6)
**Goal**: Tool connectivity + execution capabilities

#### Week 4 — MCP Core
- [ ] Implement `src/mcp_servers/mcp_client.py`
  - [ ] Server discovery
  - [ ] Request routing
  - [ ] Server lifecycle management
- [ ] Implement `src/mcp_servers/file_server.py`
  - [ ] Read file (by path)
  - [ ] Write file (with permissions)
  - [ ] List directory
  - [ ] Search files by glob/pattern
- [ ] Implement `src/mcp_servers/sqlite_server.py`
  - [ ] Execute SELECT queries
  - [ ] Execute INSERT/UPDATE/DELETE (with safety)
  - [ ] List tables and schemas

#### Week 5 — Skills Core
- [ ] Implement `src/skills/registry.py`
  - [ ] Load skills from YAML config
  - [ ] Skill discovery and metadata
  - [ ] Permission checking
- [ ] Implement `src/skills/python_executor.py`
  - [ ] RestrictedPython sandbox
  - [ ] Timeout enforcement
  - [ ] Output capture
- [ ] Implement `src/skills/data_analyzer.py`
  - [ ] CSV/Excel loading
  - [ ] pandas operations (describe, groupby, filter)
  - [ ] Return results as dict/table

#### Week 6 — Integration
- [ ] Wire MCP into orchestrator
- [ ] Wire Skills into orchestrator
- [ ] Test composite queries (RAG + MCP + Skill)
- [ ] Write integration tests

### Phase 3: Orchestration (Weeks 7-8)
**Goal**: Intelligent routing + error handling

#### Week 7 — Orchestrator Engine
- [ ] Implement intent classification
  - [ ] Patterns: question, data-fetch, analyze, generate
- [ ] Implement router
  - [ ] Route to RAG, MCP, Skills, or composite
- [ ] Implement result aggregator
- [ ] Implement error handling & fallbacks

#### Week 8 — Advanced Features
- [ ] Session memory (conversation context)
- [ ] ReAct pattern (chain-of-thought tool use)
- [ ] Multi-turn tasks (planning + execution)
- [ ] Full test coverage
- [ ] Performance optimization

### Phase 4: Industrial Connectivity (Weeks 9-10)
**Goal**: OPC UA + Modbus + specialized skills

#### Week 9 — Industrial MCP Servers
- [ ] Implement `src/mcp_servers/opcua_server.py`
  - [ ] Connect to OPC UA endpoint
  - [ ] Read node values
  - [ ] Subscribe to data changes
- [ ] Implement `src/mcp_servers/modbus_server.py`
  - [ ] Read/write holding registers
  - [ ] Read coils and discrete inputs
  - [ ] Batch operations

#### Week 10 — Industry Skills
- [ ] Skill: OEE Calculator (Availability × Performance × Quality)
- [ ] Skill: Report Generator (Word + PDF)
- [ ] Skill: Data Visualizer (time-series plots)
- [ ] Skill: SQL Query Builder
- [ ] Test with real/simulated industrial data

### Phase 5: Polish & Ship (Weeks 11-12)
**Goal**: Production-ready v1.0

#### Week 11 — UI Enhancement
- [ ] Settings panel (model selection, temperature, etc.)
- [ ] Logs viewer
- [ ] Dark mode
- [ ] Keyboard shortcuts
- [ ] Responsive layout

#### Week 12 — Finalization
- [ ] Full documentation (README, ARCHITECTURE, CAHIER_DES_CHARGES)
- [ ] User guide in French/English
- [ ] Windows installer (PyInstaller or Nuitka)
- [ ] Load testing & benchmark
- [ ] v1.0 release

---

## Milestones

| # | Milestone | Date | Deliverable |
|---|-----------|------|-------------|
| M1 | Foundation Complete | Week 3 | Chat + RAG working locally |
| M2 | MCP + Skills Ready | Week 6 | Tools + execution functional |
| M3 | Orchestrator Working | Week 8 | Smart routing + error handling |
| M4 | Industrial Features | Week 10 | OPC UA + Modbus + industry skills |
| M5 | v1.0 Release | Week 12 | Full system, installable |

---

## Testing Strategy

### Unit Tests
- `tests/test_llm_client.py`: Mock Ollama API
- `tests/test_rag_pipeline.py`: Test embedding + retrieval with sample docs
- `tests/test_mcp_client.py`: Test server discovery and routing
- `tests/test_skills.py`: Test sandbox and executors
- `tests/test_orchestrator.py`: Test intent classification + routing

### Integration Tests
- `tests/test_full_pipeline.py`: RAG → LLM → Response
- `tests/test_mcp_integration.py`: MCP → LLM → Response
- `tests/test_skills_integration.py`: Skill → LLM → Response
- `tests/test_composite.py`: RAG + MCP + Skill → LLM → Response

### Performance Tests
- `tests/test_perf_llm.py`: Latency, tokens/sec, VRAM usage
- `tests/test_perf_rag.py`: Retrieval time, accuracy
- `tests/test_perf_skills.py`: Execution time, memory

---

## Git Workflow

```bash
main        # Production-ready code
├── develop # Integration branch
├── feat/   # Feature branches
│   ├── feat/rag-pipeline
│   ├── feat/mcp-servers
│   ├── feat/skills-registry
│   └── feat/orchestrator
└── fix/    # Bugfix branches
```

## CI/CD (Future)

```yaml
# .github/workflows/test.yml
on: [push, pull_request]
jobs:
  test:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.11" }
      - run: pip install -r requirements.txt
      - run: python -m pytest tests/
```

---

## Resources

### Documentation
- [Ollama API](https://github.com/ollama/ollama/blob/main/docs/api.md)
- [ChromaDB Docs](https://docs.trychroma.com/)
- [LangChain Docs](https://python.langchain.com/docs/introduction/)
- [MCP Specification](https://spec.modelcontextprotocol.io/)
- [OPC UA (asyncua)](https://asyncua.readthedocs.io/)
- [RestrictedPython](https://restrictedpython.readthedocs.io/)

### Tools
- `ollama list` — list installed models
- `ollama ps` — show running models
- `ollama pull <model>` — download model
- `nvidia-smi` — monitor GPU usage
- `streamlit run app.py` — launch UI
