# Architecture Document

## System Architecture

### High-Level Design

```
┌─────────────────────────────────────────────────────────────────────┐
│                        USER INTERFACE                                 │
│              Streamlit / Gradio / FastAPI + React                     │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────────┐
│                         ORCHESTRATOR                                  │
│  Intent Classification → Router → Execute → Aggregate → Respond      │
│                                                                       │
│  1. Receive user query                                               │
│  2. Classify intent (question / action / data fetch)                 │
│  3. Route to appropriate layer(s)                                    │
│  4. Execute (RAG retrieve / MCP call / Skill run)                    │
│  5. Aggregate results                                                │
│  6. Generate response via LLM                                        │
└──────────────────────────┬──────────────────────────────────────────┘
          ┌────────────────┼────────────────┐
          ▼                ▼                ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│     RAG      │  │     MCP      │  │   SKILLS     │
│   LAYER      │  │   LAYER      │  │   LAYER      │
├──────────────┤  ├──────────────┤  ├──────────────┤
│ ChromaDB     │  │ File Server  │  │ Python Exec  │
│ Embeddings   │  │ SQLite Srv   │  │ Data Analyze │
│ LangChain    │  │ OPC UA Srv   │  │ Report Gen   │
│ Retrieval    │  │ Git Srv      │  │ DB Queries   │
└──────────────┘  └──────────────┘  └──────────────┘
          └────────────────┬────────────────┘
                           ▼
┌──────────────────────────────────────────────────────────────────────┐
│                          LLM LAYER                                     │
│                    Ollama (Llama 3.1 8B / Mistral 7B)                 │
│                        NVIDIA RTX 3050 (CUDA)                         │
└──────────────────────────────────────────────────────────────────────┘
```

## Layer Details

### 1. LLM Layer

**Purpose**: Core reasoning engine. Processes queries, generates responses.

**Components**:
- `OllamaClient` — interfaces with Ollama API
- Model management (pull, switch, configure)
- Prompt templating engine
- Context window management (8K-32K tokens)

**Tech Stack**:
- Ollama (model server)
- Requests / HTTPX (Python client)
- CUDA 12.x (GPU acceleration)

**RTX 3050 Tuning**:
- Models: 7B-8B parameters (quantized Q4_K_M or Q5_K_M)
- Context: up to 8192 tokens
- Batch size: 512
- Flash Attention 2 enabled

### 2. RAG Layer

**Purpose**: Grounds LLM responses in your private data.

**Pipeline**:
```
Documents → Chunking → Embeddings → ChromaDB → Retrieval → Context
```

**Components**:
- `DocumentIngestor` — reads PDF, DOCX, TXT, HTML, Markdown
- `TextSplitter` — recursive character splitting (512 chunks, 64 overlap)
- `EmbeddingModel` — `all-MiniLM-L6-v2` (384 dim, fast) or `bge-base-en-v1.5` (768 dim, accurate)
- `VectorStore` — ChromaDB with local persistence at `data/chroma_db/`
- `Retriever` — similarity search with MMR reranking
- `ContextBuilder` — assembles top-k chunks + query → LLM prompt

**Tech Stack**:
- ChromaDB
- LangChain or LlamaIndex
- sentence-transformers
- PyMuPDF (PDF), python-docx (DOCX), pandoc (conversion)

### 3. MCP Layer — Connection Layer

**Purpose**: Standardized protocol for tool connectivity.

**Architecture**:
```
MCP Client ←→ MCP Transport ←→ MCP Server(s)
```

**Built-in Servers**:
| Server | Capabilities |
|--------|-------------|
| `file_server.py` | Read, write, list, search files |
| `sqlite_server.py` | Query SQLite databases |
| `git_server.py` | Clone, commit, status, diff |
| `opcua_server.py` | Read/write OPC UA nodes |
| `modbus_server.py` | Read/write Modbus registers |

**MCP Client** (`mcp_client.py`):
- Discovers available servers
- Routes requests to the correct server
- Handles authentication
- Manages server lifecycle (start/stop)

**Tech Stack**:
- Python stdlib (subprocess, asyncio)
- MCP protocol specification
- asyncua (OPC UA), pymodbus (Modbus)

### 4. Skills Layer — Execution Layer

**Purpose**: Takes actions beyond answering.

**Skill Lifecycle**:
```
Trigger → Select → Execute → Validate → Return
```

**Built-in Skills**:
| Skill | Description |
|-------|-------------|
| `python_executor` | Run Python code in sandboxed environment |
| `data_analyzer` | pandas/numpy analysis on CSV/Excel data |
| `report_generator` | Create Word/Excel/PDF reports |
| `sql_query` | Execute SQL queries against databases |
| `file_operations` | Read/write/manage files |
| `opcua_connector` | Acquire industrial process data |
| `visualization` | Generate charts and plots |

**Skill Registry** (`skills_registry.yaml`):
- Skill name, description, parameters
- Required permissions
- Execution timeout
- Sandbox configuration

**Tech Stack**:
- Python subprocess with resource limits
- RestrictedPython for code sandboxing
- pandas, numpy, matplotlib, openpyxl, python-docx

### 5. Orchestrator

**Purpose**: Central decision-making engine.

**Flow**:
```
1. Receive user query
2. LLM classifies intent:
   a. "What is..." → RAG lookup
   b. "Read file..." → MCP file server
   c. "Analyze..." → Skills (data_analyzer)
   d. "Send report..." → MCP + Skills composite
3. Execute selected components
4. Aggregate all results
5. LLM generates final response
6. Return to UI
```

**Tech Stack**:
- LangChain or custom state machine
- JSON-based communication between layers
- Async I/O for parallel execution

### 6. Interface Layer

**Options**:

| Option | Pros | Cons |
|--------|------|------|
| Streamlit | Fast development, Python-only | Limited customization |
| Gradio | Great for ML demos, sharing | Less control over layout |
| FastAPI + React | Production-grade, flexible | More setup work |

**Recommended**: Start with Streamlit, migrate to FastAPI + React for production.

## Data Flow — Complete Example

**User query**: "Analyze last month's OEE from the production database and generate a report"

```
1. Orchestrator receives query
2. LLM classifies: needs data (MCP) + analysis (Skill) + report (Skill)
3. MCP: sqlite_server queries OEE data from production DB
4. Skill: data_analyzer runs pandas analysis on OEE data
5. Skill: report_generator creates formatted Word report
6. RAG (optional): retrieves relevant OEE methodology docs
7. Orchestrator aggregates: analysis results + report path + context
8. LLM generates final response with summary
9. UI displays response + provides report download link
```

## Performance Considerations (RTX 3050)

| Component | VRAM Usage | RAM Usage | Disk |
|-----------|-----------|-----------|------|
| LLM (8B Q4) | ~4.5 GB | ~1 GB | ~4.5 GB |
| ChromaDB | — | ~500 MB | ~1 GB (per 10K docs) |
| Embeddings | ~500 MB | ~200 MB | ~200 MB |
| Total | ~5 GB | ~2 GB | ~6 GB |

**Optimizations**:
- Use 4-bit quantized models (Q4_K_M)
- Limit RAG to top-5 chunks
- Stream responses instead of buffering
- Use GPU only for LLM inference
- Embeddings run on CPU (fast enough)
