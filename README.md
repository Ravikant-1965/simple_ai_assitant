# 🤖 Agentic RAG Pipeline & Full-Stack AI Assistant

An **Agentic RAG (Retrieval-Augmented Generation) AI Assistant** built **completely from scratch** in **Python**, **FastAPI**, **ChromaDB**, and **React**—without relying on black-box agent frameworks like LangChain or CrewAI.

It combines a **multi-step agentic tool-calling loop**, a **persistent ChromaDB vector knowledge base**, **real-time HTTP token streaming**, **atomic JSON chat persistence**, and **both a ChatGPT-style React Web UI and an Interactive CLI**.

---

## 📑 Table of Contents

- [Why We Migrated from Ollama to Groq + Local Embeddings](#-why-we-migrated-from-ollama-to-groq--local-embeddings)
- [Features](#-features)
- [Architecture & Flow Diagrams](#-architecture--flow-diagrams)
  - [1. Full-Stack System Architecture](#1-full-stack-system-architecture)
  - [2. Agentic Multi-Step Tool-Calling Loop](#2-agentic-multi-step-tool-calling-loop)
  - [3. RAG Indexing & Retrieval Pipeline](#3-rag-indexing--retrieval-pipeline)
- [Project Structure](#-project-structure)
- [Prerequisites](#-prerequisites)
- [Installation & Quick Start](#-installation--quick-start)
- [Environment & Configuration](#-environment--configuration)
- [REST API Endpoints](#-rest-api-endpoints)
- [Interactive CLI Commands](#-interactive-cli-commands)
- [Tools & Extending the Agent](#-tools--extending-the-agent)
- [Tech Stack](#-tech-stack)

---

## ⚡ Why We Migrated from Ollama to Groq + Local Embeddings

This project originally started using **local Ollama** (`qwen3:4b` for chat/tool calling and `nomic-embed-text` for embeddings). While great for initial prototyping, we transitioned away from Ollama for two practical engineering reasons:

| Challenge with Local Ollama | How We Solved It |
| :--- | :--- |
| **High Inference Latency (Time-Taking):** Running local LLMs on laptop CPU/RAM caused noticeable delays—especially during **multi-step chained tool calling** where the model is invoked multiple times per user turn. | Switched LLM inference to **Groq Cloud API** (`openai/gpt-oss-120b`), delivering near-instant token streaming while keeping the **exact same OpenAI Python SDK** (`base_url` swap in `.env`). |
| **Heavy RAM Constraints:** Hosting an Ollama model server alongside FastAPI, ChromaDB, and a React dev server consumed excessive memory and slowed down development. | Replaced Ollama's embedding server with in-process **`sentence-transformers`** (`nomic-ai/nomic-embed-text-v1.5`) and migrated from a flat `vector_store.json` linear scan to **ChromaDB (`PersistentClient`)** for fast, disk-persisted vector search. |

> **Note:** Because the backend uses the standard OpenAI-compatible client (`OpenAI(base_url=..., api_key=...)`), you can still switch back to local Ollama anytime by uncommenting the Ollama variables in `backend/.env`—zero code changes required.

---

## ✨ Features

- **Built Completely From Scratch:** No LangChain, LlamaIndex, or CrewAI abstractions—every piece (token accumulation, tool dispatch, chunking, cosine similarity, and memory persistence) is written directly in clean Python.
- **Agentic RAG (Not Naive RAG):** Instead of blindly injecting vector search results into every prompt, retrieval is exposed as an autonomous tool (`search_knowledge_base`). The LLM decides *when* to query the knowledge base, rewrites the user's question into an optimized search query, and cites exact sources (`[filename #chunk_id]`).
- **Persistent Vector Database (ChromaDB):** Indexes `.txt` documents from `KnowledgeBase/` into `./chromadbStorage` using **HNSW cosine similarity**, preventing re-embedding on subsequent startups.
- **Multi-Step Chained Tool Calling:** Runs up to `MAX_STEPS = 5` autonomous reasoning iterations per user turn, supporting sequential or parallel tool execution with `try/except` fault isolation.
- **Real-Time Token Streaming:** Streams tokens live from Groq → FastAPI `StreamingResponse` → Browser `ReadableStream` → React UI, with Markdown formatting (`react-markdown`).
- **Dual Mode (Web UI + CLI):**
  - **Web UI (React + Vite):** ChatGPT-style sidebar to create new chats, resume previous sessions, and delete chats with a confirmation modal.
  - **CLI (`simple_ai_assistant.py`):** Interactive terminal loop supporting `/new`, `/chats`, `/resume`, and `/delete`.
- **Crash-Safe Chat Persistence:** Conversations are saved inside `backend/chat_history/` as JSON files using a temporary file + atomic `os.replace()` write so files are never left half-written or corrupted.
- **Debug Tracing:** Toggle `DEBUG=True` in `.env` to trace tool selections, parsed arguments, and retrieved chunk scores in real time.

---

## 🔄 Architecture & Flow Diagrams

### 1. Full-Stack System Architecture

```mermaid
flowchart LR
    subgraph Browser["Frontend (React + Vite :5173)"]
        UI["Chat UI & Sidebar"]
        MD["react-markdown Renderer"]
        RS["Fetch ReadableStream"]
        UI --> RS
        RS --> MD
    end

    subgraph Server["Backend (FastAPI :8000)"]
        API["main.py (CORS + REST Endpoints)"]
        Agent["simple_ai_assistant.py (Agent Loop)"]
        Tools["tools.py (Tool Dispatcher)"]
        RAG["rag.py (ChromaDB + Embeddings)"]
        Mem["memory.py (Atomic JSON Storage)"]
        API --> Agent
        Agent --> Tools
        Tools --> RAG
        Agent --> Mem
    end

    subgraph External["External Services & Local Disk"]
        Groq["Groq Cloud API (LLM Inference)"]
        Weather["wttr.in Weather API"]
        Chroma["./chromadbStorage (HNSW Index)"]
        Disk["./chat_history/*.json"]
    end

    RS <-->|"HTTP POST / StreamingResponse"| API
    Agent <-->|"OpenAI SDK (stream=True)"| Groq
    Tools -->|"HTTP GET"| Weather
    RAG <--> Chroma
    Mem <--> Disk
```

---

### 2. Agentic Multi-Step Tool-Calling Loop

```mermaid
flowchart TD
    Start(["User sends message"]) --> AppendUser["Append user message to history"]
    AppendUser --> Loop{"Step < MAX_STEPS (5)?"}

    Loop -->|"Yes"| CallLLM["Call Groq LLM (stream=True, tools=TOOLS)"]
    CallLLM --> CheckStream{"Stream delta type?"}

    CheckStream -->|"delta.content"| YieldToken["Yield token live to Frontend / CLI"]
    CheckStream -->|"delta.tool_calls"| Accumulate["Reassemble fragmented tool name & JSON args"]

    YieldToken --> DoneStream
    Accumulate --> DoneStream{"Tool calls requested?"}

    DoneStream -->|"No (Final Answer)"| Save["Save chat atomically to chat_history/*.json"]
    Save --> End(["Return & display complete response"])

    DoneStream -->|"Yes"| AppendReq["Append assistant tool_calls payload to history"]
    AppendReq --> ExecTool["execute_tool_call() with try/except isolation"]
    ExecTool --> Route{"Which tool?"}

    Route -->|"search_knowledge_base"| KB["Query ChromaDB top-k chunks"]
    Route -->|"get_city_weather"| Wttr["Fetch live weather via wttr.in"]
    Route -->|"get_current_time"| Clock["Read local system datetime"]

    KB --> AppendObs["Append role: 'tool' result to history"]
    Wttr --> AppendObs
    Clock --> AppendObs
    AppendObs --> Loop

    Loop -->|"No (Limit Reached)"| Fallback["Yield fallback message & save"]
    Fallback --> End
```

---

### 3. RAG Indexing & Retrieval Pipeline

```mermaid
flowchart LR
    subgraph Indexing["Startup Indexing (Runs once if collection is empty)"]
        KB["KnowledgeBase/*.txt (8 policy & tech docs)"] --> Load["load_documents()"]
        Load --> Chunk["chunk_document() (split by double newline)"]
        Chunk --> Embed["SentenceTransformer (nomic-embed-text-v1.5)"]
        Embed --> Upsert["collection.upsert() into ChromaDB (HNSW cosine)"]
    end

    subgraph Retrieval["Query-Time Retrieval"]
        Q["LLM search query"] --> QEmbed["Encode query to vector"]
        QEmbed --> Search["collection.query(n_results=top_k)"]
        Search --> Score["Convert cosine distance: score = 1.0 - distance"]
        Score --> Format["Format as '[source #chunk_id]' context blocks"]
    end
```

---

## 📂 Project Structure

```text
Simple AI assistant/
├── backend/
│   ├── main.py                      # FastAPI server, CORS middleware & REST endpoints
│   ├── simple_ai_assistant.py       # Streaming agent loop, CLI mode & session helpers
│   ├── tools.py                     # Tool functions, JSON schemas (TOOLS) & dispatcher
│   ├── rag.py                       # Document chunking, SentenceTransformer & ChromaDB
│   ├── memory.py                    # Atomic JSON chat save, list, load & delete
│   ├── Utilities/
│   │   └── utilities.py             # Conditional DEBUG logger
│   ├── KnowledgeBase/               # Domain .txt files indexed into ChromaDB
│   │   ├── company_policy.txt
│   │   ├── hiring_process.txt
│   │   ├── hr_docs.txt
│   │   ├── leave_policy.txt
│   │   ├── medical_policy.txt
│   │   ├── rca_docs.txt
│   │   ├── tech_docs.txt
│   │   └── travel_expense.txt
│   ├── Code Snippets/               # Practice & prototype scripts (streaming, ChromaDB, etc.)
│   ├── chromadbStorage/             # Persistent ChromaDB vector store on disk
│   ├── chat_history/                # Saved chat session JSON files
│   ├── requirements.txt             # Python dependencies
│   └── .env                         # API keys & runtime configuration (ignored by git)
├── frontend/
│   ├── src/
│   │   ├── App.jsx                  # Root layout & chat/sidebar state orchestration
│   │   ├── App.css
│   │   ├── main.jsx
│   │   └── components/
│   │       ├── Sidebar.jsx          # Chat list, "+ New Chat" & delete confirmation modal
│   │       ├── Sidebar.css
│   │       ├── ChatMessages.jsx     # Auto-scrolling message container
│   │       ├── ChatMessages.css
│   │       ├── ChatMessage.jsx      # User/bot bubble with react-markdown rendering
│   │       ├── ChatMessage.css
│   │       ├── ChatInput.jsx        # ReadableStream consumer & message input bar
│   │       └── ChatInput.css
│   ├── vite.config.js               # Vite config (Cache-Control: no-store in dev)
│   └── package.json
├── .gitignore
└── README.md
```

---

## ⚙️ Prerequisites

- **Python 3.10+**
- **Node.js 18+ & npm** (for the React frontend)
- **Groq API Key** (free tier available at [console.groq.com](https://console.groq.com)) — *or a local Ollama server if switching back via `.env`*.

---

## 🚀 Installation & Quick Start

### 1. Clone the repository
```bash
git clone https://github.com/Ravikant-1965/simple_ai_assitant.git
cd "simple_ai_assitant"
```

### 2. Setup & Run the Backend (FastAPI)
```bash
# Create and activate a virtual environment at project root
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# Install Python dependencies
cd backend
pip install -r requirements.txt
```

Create a `backend/.env` file using the configuration section below, then start the API server:
```bash
uvicorn main:app --reload --port 8000
```
> **First run note:** `SentenceTransformer` downloads `nomic-ai/nomic-embed-text-v1.5` (~250 MB) once and caches it locally, then indexes `KnowledgeBase/` into `backend/chromadbStorage/`. Subsequent startups load from disk immediately.

### 3. Setup & Run the Frontend (React + Vite)
Open a **second terminal**:
```bash
cd frontend
npm install
npm run dev
```
Open **[http://localhost:5173](http://localhost:5173)** in your browser.

### 4. (Optional) Run in Terminal CLI Mode Only
You can also interact directly from the terminal without React or FastAPI:
```bash
cd backend
python3 simple_ai_assistant.py
```

---

## 🔧 Environment & Configuration

Create `backend/.env` with the following variables:

```env
# --- Active Cloud LLM Configuration (Groq) ---
BASE_URL=https://api.groq.com/openai/v1
API_KEY=your_groq_api_key_here
MODEL=openai/gpt-oss-120b
DEBUG=True

# --- Local Embeddings & RAG Configuration ---
EMBED_MODEL=nomic-ai/nomic-embed-text-v1.5
KB_FOLDER=KnowledgeBase
CHAT_FOLDER=chat_history

# --- Optional: Local Ollama Fallback ---
# BASE_URL=http://127.0.0.1:11434/v1
# API_KEY=dummy_key
# MODEL=qwen3:4b
```

| Variable | Purpose |
| :--- | :--- |
| `BASE_URL` | OpenAI-compatible inference endpoint (Groq by default; swap to `http://127.0.0.1:11434/v1` for Ollama). |
| `API_KEY` | API key for Groq (any dummy string if using local Ollama). |
| `MODEL` | Model identifier supporting OpenAI-style function/tool calling. |
| `DEBUG` | Set to `True` to print tool execution traces and RAG similarity scores in the terminal. |
| `EMBED_MODEL` | HuggingFace embedding model loaded locally via `sentence-transformers`. |
| `KB_FOLDER` | Directory containing `.txt` files to chunk and embed into ChromaDB. |
| `CHAT_FOLDER` | Directory where conversation `.json` files are saved and loaded from. |

---

## 🌐 REST API Endpoints

Exposed by `backend/main.py` on port `8000`:

| Method | Endpoint | Request Body | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/chat` | `{ "message": "..." }` | Streams AI response tokens in real time (`text/plain`) while executing intermediate RAG/tool calls and auto-saving the chat. |
| `GET` | `/api/chats` | — | Lists all saved conversations sorted by most recently updated. |
| `POST` | `/api/new-chat` | — | Resets the active conversation context (`[SYSTEM_PROMPT]`) for a fresh chat. |
| `POST` | `/api/resume-chat` | `{ "path": "..." }` | Loads a saved chat JSON file into active memory and returns visible messages to React. |
| `POST` | `/api/delete-chat` | `{ "path": "..." }` | Deletes the selected chat JSON file from disk and resets active state if it was open. |

---

## 💬 Interactive CLI Commands

When running `python3 simple_ai_assistant.py` in terminal mode, these commands are intercepted locally before reaching the LLM:

| Command | Action |
| :--- | :--- |
| `/new` | Starts a fresh conversation while keeping previous saved chats intact. |
| `/chats` | Prints a numbered list of all saved conversations with last-updated timestamps. |
| `/resume` | Lets you pick a saved conversation by number and restore its full message history. |
| `/delete` | Lets you select a saved conversation by number and remove it from disk. |
| `exit` / `bye` / `quit` | Exits the CLI loop cleanly. |

---

## 🛠️ Tools & Extending the Agent

The assistant currently ships with **3 registered tools** in `backend/tools.py`:

1. `get_current_time()` — Returns the current local date and time.
2. `get_city_weather(city)` — Queries `wttr.in` for live city weather.
3. `search_knowledge_base(query)` — Runs semantic cosine similarity search against ChromaDB and returns top-k passages with `[source #chunk_id]` headers.

### How to Add a New Tool
You don't need to touch `simple_ai_assistant.py` or `main.py` to add capabilities. Just make 3 edits inside `backend/tools.py`:

1. **Write the Python function:**
   ```python
   def my_new_tool(param: str):
       return f"Result for {param}"
   ```
2. **Add its JSON schema to `TOOLS`** (the `description` guides the LLM on *when* to invoke it):
   ```python
   {
       "type": "function",
       "function": {
           "name": "my_new_tool",
           "description": "Clear description of what this tool does.",
           "parameters": {
               "type": "object",
               "properties": {
                   "param": {"type": "string", "description": "Input value"}
               },
               "required": ["param"]
           }
       }
   }
   ```
3. **Register it in `FUNCTION_NAME_TO_FUNCTION_MAP`:**
   ```python
   FUNCTION_NAME_TO_FUNCTION_MAP = {
       "get_current_time": get_current_time,
       "get_city_weather": get_city_weather,
       "search_knowledge_base": search_knowledge_base,
       "my_new_tool": my_new_tool,
   }
   ```

---

## 🧰 Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Frontend** | React 19, Vite, `react-markdown`, Fetch `ReadableStream` |
| **Backend API** | FastAPI, Uvicorn, Pydantic, `StreamingResponse` |
| **LLM Inference** | Groq Cloud API (`openai/gpt-oss-120b`) via `openai` Python SDK |
| **Embeddings** | `sentence-transformers` (`nomic-ai/nomic-embed-text-v1.5`) |
| **Vector Database** | ChromaDB (`PersistentClient`, HNSW Cosine Similarity) |
| **Persistence** | Atomic local JSON files (`os.replace`) |

---

*Inspired by [MAZHARMIK/python-ai-agent-ollama](https://github.com/MAZHARMIK/python-ai-agent-ollama), evolved into a full-stack Agentic RAG pipeline with Groq, local Sentence-Transformers, ChromaDB, FastAPI, and React.*
