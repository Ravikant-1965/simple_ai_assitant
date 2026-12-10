# 🤖 Agentic RAG Pipeline & Full-Stack AI Assistant

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![OpenAI SDK](https://img.shields.io/badge/OpenAI%20SDK-Compatible%20API-412991?logo=openai&logoColor=white)](https://github.com/openai/openai-python)
[![Model](https://img.shields.io/badge/Text%20Model-Groq%20(gpt--oss--120b)-F55036)](https://console.groq.com/)
[![Embeddings](https://img.shields.io/badge/Embeddings-nomic--embed--text--v1.5-FF9D00)](https://huggingface.co/nomic-ai/nomic-embed-text-v1.5)
[![ChromaDB](https://img.shields.io/badge/Vector%20DB-ChromaDB%20(HNSW)-FF6F61)](https://www.trychroma.com/)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/Frontend-React%20%2B%20Vite-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![FastMCP](https://img.shields.io/badge/MCP-FastMCP-198754)](https://gofastmcp.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

<p align="center">
  <img src="./assets/demo.svg" alt="Agentic RAG Pipeline &amp; AI Assistant Animated Demo" width="100%" />
</p>

---

## 🚀 What is this?

An **Agentic RAG (Retrieval-Augmented Generation) AI Assistant** written completely from scratch in **Python**, without using heavy agent frameworks like LangChain or CrewAI that hide how things actually work under the hood.

It connects to an LLM through the **OpenAI-compatible Python SDK**, remembers the ongoing chat, stores every conversation safely on disk so you can resume or delete it anytime, follows a custom system prompt, streams replies token by token, and runs multi-step tools on its own. It also answers company policy questions from your own local documents (**Agentic RAG**) using **ChromaDB**, cites the exact file and section where it found the answer, and honestly tells you when the documents do not have that information.

On top of the core Python agent, this project also includes a **FastAPI backend + React Web UI** with live streaming and chat management, plus **three standalone MCP (Model Context Protocol) servers** built with **FastMCP** (`utilities.py`, `weather_server.py`, and `KnowledgeBase/knowledgeBaseServer.py`). Right now, the main assistant runs tools directly from `tools.py`—wiring the agent into an MCP client is the next step ahead.

> [!NOTE]
> 🌱 **Work in progress:** This repository is actively evolving step by step. Local persistent memory, real-time token streaming, **ChromaDB** vector indexing, a **React + FastAPI** web interface, and standalone **MCP servers** are already built. Next up: connecting the main agent directly to those MCP servers as an MCP client and expanding multimodal tool support.

---

## ⚡ Why We Shifted Away from Ollama

This project originally began with **Ollama** running locally (`qwen3:4b` for chat/tool calling and `nomic-embed-text` for embeddings). As the project grew to support multi-step tool calling, RAG, and a full-stack React + FastAPI web server, running Ollama locally created two major practical hurdles on standard laptop hardware:

| Limitation with Local Ollama | What We Changed To | Why This Helped |
| :--- | :--- | :--- |
| **Slow Response Time:** Local CPU/laptop inference took noticeable time per request—and during **chained tool calling** (where the model is called 2 to 5 times for one question), waiting for every round felt sluggish. | Shifted text generation to **Groq Cloud API** (`openai/gpt-oss-120b`) using the **exact same OpenAI Python SDK**. | Tokens stream back almost instantly even across multi-step tool loops, without changing the agent design. |
| **Hardware & RAM Constraints:** Keeping Ollama's LLM server and embedding server loaded in memory alongside FastAPI, ChromaDB, and the React Vite server pushed laptop RAM usage too high. | Moved embeddings to an in-process **`sentence-transformers`** model (`nomic-ai/nomic-embed-text-v1.5`) and upgraded storage from `vector_store.json` to **ChromaDB (`PersistentClient`)**. | Vectors are generated once and saved on disk (`backend/chromadbStorage/`), keeping runtime memory usage lighter and search fast. |

> 💡 **Easy to switch back:** Because `simple_ai_assistant.py` uses `OpenAI(base_url=..., api_key=...)`, you can return to local Ollama (`qwen3:4b`) anytime just by swapping the environment variables in `backend/.env`.

---

## ✨ Features

| | Feature | Details |
| :--- | :--- | :--- |
| 🧠 | **Conversation memory** | Since LLMs do not remember past API calls, the backend keeps a `messages` list and sends the conversation context on every turn. |
| 💬 | **Saved chats** | Every completed turn is saved as a JSON file in `backend/chat_history/`. Close the app anytime and pick up right where you stopped. |
| ▶️ | **Continue or start fresh** | In CLI mode, the script checks for past chats at startup and asks whether you want to resume the last one. Starting fresh is the default unless you say `y`. |
| ⌨️ | **Chat commands** | `/new` starts a fresh chat, `/chats` lists all saved sessions, `/resume` opens a selected chat, and `/delete` deletes one. Handled in Python, so the LLM never sees these commands. |
| 🧷 | **Safe writes** | `memory.py` writes data to a `.tmp` file first and swaps it in using `os.replace()`. Even if the app crashes mid-save, your old chat file stays safe. |
| 🚫 | **System prompt is never saved** | `SYSTEM_PROMPT` is rebuilt in code on every startup, so updating the assistant's instructions automatically applies when resuming old chats too. |
| 🎭 | **System prompt** | Controls the assistant's tone, behaviour, and response length limit. |
| 🔧 | **Tool calling** | External functions are described using JSON Schema in `tools.py` and executed locally by Python when requested by the model. |
| 🔗 | **Chained tool calls** | Runs inside a bounded `for step in range(MAX_STEPS)` loop (`MAX_STEPS = 5`) so the model can run multiple tools in sequence without ever getting stuck in an infinite loop. |
| 📝 | **Required parameters** | Schemas enforce required inputs—for example, `get_city_weather` requires `city`, and `search_knowledge_base` requires `query`. |
| 🛡️ | **Safe errors** | Tool calls run inside `try/except`. If an error happens, the error text is sent back to the model as a `"tool"` message instead of crashing the program. |
| 🪲 | **Debug trace** | Setting `DEBUG=True` in `.env` prints `LOG:` traces showing step numbers, tool arguments, execution outputs, and RAG similarity scores. |
| ⚡ | **Streaming responses** | Replies appear word by word as the model generates them—both in the terminal (`stream_chat`) and in the browser (`generate_chat_stream`). |
| ⏹️ | **Stop with Ctrl+C** | In CLI mode, pressing `Ctrl+C` cleanly stops execution without ugly tracebacks. |
| 🧵 | **Streamed tool calls** | With `stream=True`, tool names and JSON arguments arrive in tiny broken pieces across chunks. Our code stitches them back together by `tc.index` using `SimpleNamespace` before running them. |
| 🚧 | **Step-limit fallback** | If the model cannot reach a final answer within `MAX_STEPS = 5`, it outputs a clear fallback message instead of hanging. |
| 📚 | **Agentic RAG** | The model decides *on its own* when to call `search_knowledge_base`. Python runs the vector search, so the LLM never touches the database directly. |
| ✂️ | **Chunking with metadata** | Each `.txt` document is split on blank lines (`\n\n`) so one section equals one chunk, preserving its heading along with `source` and `chunk_id` metadata. |
| 💾 | **Persistent ChromaDB vector store** | Chunks are embedded once using `nomic-ai/nomic-embed-text-v1.5` and stored on disk in `chromadbStorage/` using HNSW cosine indexing—subsequent starts load straight from disk. |
| 📎 | **Grounded answers with citations** | Retrieved passages are tagged with `[filename #chunk_id]` headers so the assistant cites the exact document source. |
| 🌐 | **Full-stack React + FastAPI UI** | Includes a ChatGPT-style React frontend (`frontend/`) with real-time `ReadableStream` streaming, Markdown rendering (`react-markdown`), a chat history sidebar, and a 3-dot delete confirmation modal. |
| 🧪 | **Standalone learning snippets** | `backend/Code Snippets/` holds focused practice scripts (`chroma_simple.py`, `stream_test.py`, `stream_tools_test.py`, `mcp_client_test.py`, etc.) used while building each stage. |
| 🔌 | **MCP servers** | Three standalone FastMCP servers in `backend/mcp_servers/` expose the same tools (`utilities.py`, `weather_server.py`, `KnowledgeBase/knowledgeBaseServer.py`), alongside a test client in `Code Snippets/mcp_client_test.py`. Not wired into the main agent yet. |
| 📦 | **Self-contained KB server** | `backend/mcp_servers/KnowledgeBase/` carries its own `rag.py` copy next to `knowledgeBaseServer.py` so the MCP server stays independent from the main agent's imports. |

---

## 🔄 How It Works

The LLM **never executes code on its own**. It only replies with a structured request asking for a tool. Our Python code executes that tool locally, passes the result back into the chat history, and repeats the cycle until the model gives a normal text reply.

```mermaid
flowchart TD
    User(["User sends a prompt"]) --> AddMsg["Append {role: 'user', content} to messages[]"]
    AddMsg --> CheckStep{"step < MAX_STEPS (5)?"}

    CheckStep -->|"Yes"| CallLLM["Call Groq LLM via OpenAI SDK (stream=True, tools=TOOLS)"]
    CallLLM --> ReadChunk{"Inspect delta chunk"}

    ReadChunk -->|"delta.content"| StreamOut["Stream token live to React UI / Terminal"]
    ReadChunk -->|"delta.tool_calls"| StitchTC["Stitch fragmented name & JSON arguments by tc.index"]

    StreamOut --> ToolCheck
    StitchTC --> ToolCheck{"Any tool_calls requested?"}

    ToolCheck -->|"No (Final Answer)"| SaveTurn["Append assistant reply & save_chat() via os.replace"]
    SaveTurn --> Done(["Done"])

    ToolCheck -->|"Yes"| SaveReq["Append assistant message with tool_calls payload"]
    SaveReq --> RunTools["execute_tool_call(): json.loads(args) -> fn(**args)"]
    RunTools --> ToolRoute{"Which tool?"}

    ToolRoute -->|"search_knowledge_base"| Chroma["Query ChromaDB (HNSW cosine) for top-k chunks"]
    ToolRoute -->|"get_city_weather"| Wttr["GET wttr.in/{city}?format=3"]
    ToolRoute -->|"get_current_time"| Clock["Read local datetime"]

    Chroma --> Obs["Append {role: 'tool', tool_call_id, content} to messages[]"]
    Wttr --> Obs
    Clock --> Obs
    Obs --> CheckStep

    CheckStep -->|"No (Limit Reached)"| Fallback["Return fallback message & save"]
    Fallback --> Done
```

<details>
<summary>📖 <strong>The 4-step loop in plain words (click to expand)</strong></summary>

1. **Send prompt + tools:** Our code sends the conversation `messages` list along with the JSON schemas (`TOOLS`) to the model.
2. **Model asks for a tool:** Instead of guessing, the model responds with a tool request—for example, `get_city_weather(city="Bangalore")` or `search_knowledge_base(query="paternity leave")`.
3. **Python runs the tool:** Our code executes the real Python function inside `tools.py` and appends the output back into `messages` with `"role": "tool"` and the matching `tool_call_id`.
4. **Model observes and continues:** The model reads the tool result and either calls another tool (multi-step chaining) or writes the final natural-language answer.

This cycle repeats up to **`MAX_STEPS = 5`** times per user message.

</details>

- ⚡ **Streaming:** Every LLM call runs with `stream=True`. Normal text tokens (`delta.content`) are yielded/printed as soon as they arrive, while tool-call chunks (`delta.tool_calls`) are collected fragment by fragment and executed only once the stream completes.
- 🔌 **MCP status:** The main agent currently executes tools through `backend/tools.py`. The MCP servers in `backend/mcp_servers/` are separate standalone processes exposing the same capabilities and are tested independently via `mcp_client_test.py`.

---

## 🌐 Full-Stack Web UI & REST APIs

Beyond the terminal CLI, this project includes a **React + FastAPI** web layer so users can chat from a browser with real-time typing and visual chat history management.

```mermaid
flowchart LR
    subgraph Frontend["React + Vite (localhost:5173)"]
        Sidebar["Sidebar.jsx (List, + New Chat, Delete Modal)"]
        Input["ChatInput.jsx (Fetch + ReadableStream)"]
        View["ChatMessages.jsx + ChatMessage.jsx (react-markdown)"]
    end

    subgraph Backend["FastAPI (localhost:8000)"]
        API["main.py (CORS + REST Endpoints)"]
        Loop["simple_ai_assistant.py (generate_chat_stream)"]
        Mem["memory.py (Atomic JSON Storage)"]
        API --> Loop
        API --> Mem
        Loop --> Mem
    end

    Input <-->|"POST /api/chat (StreamingResponse)"| API
    Sidebar <-->|"GET/POST /api/chats, /new-chat, /resume-chat, /delete-chat"| API
```

| Method | Endpoint | Request Body | What It Does |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/chat` | `{"message": "..."}` | Streams tokens live (`text/plain` via `StreamingResponse`), runs intermediate RAG/tool calls, and saves the chat automatically. |
| `GET` | `/api/chats` | — | Returns all saved chat sessions from `chat_history/` sorted newest first. |
| `POST` | `/api/new-chat` | — | Resets active backend `messages` back to `[SYSTEM_PROMPT]` and clears `chat_file_path`. |
| `POST` | `/api/resume-chat` | `{"path": "..."}` | Loads the chosen JSON file into active memory and returns `user`/`assistant` messages for the UI. |
| `POST` | `/api/delete-chat` | `{"path": "..."}` | Deletes the `.json` file using `delete_chat()` and resets active state if the open chat was deleted. |

---

## 💬 Saved Chats (Persistent Memory)

For an LLM, "memory" is simply the `messages` list sent with each request. Saving memory means writing that list to a JSON file, and loading memory means reading it back. `backend/memory.py` handles this with one JSON file per conversation:

```text
backend/chat_history/
├── chat_20261129_112038.json
├── chat_20261129_112117.json
└── chat_20261129_122902.json
```

Each saved JSON file looks like this:

```json
{
  "title": "What is the paternity leave policy?",
  "updated": "2026-11-29 12:29:02",
  "messages": [
    { "role": "user", "content": "What is the paternity leave policy?" },
    { "role": "assistant", "content": "Employees receive 2 weeks of fully paid paternity leave..." }
  ]
}
```

### How it behaves

| Moment | What happens |
| :--- | :--- |
| **CLI Start** | If saved chats exist in `chat_history/`, the script asks whether to continue the last conversation (`y/n`). Answering `y` loads it; anything else starts fresh. |
| **After every completed turn** | Both CLI and Web UI (`generate_chat_stream`) save the conversation automatically. A brand-new chat gets a timestamped filename (`chat_YYYYMMDD_HHMMSS.json`). |
| **`/new` (or `+ New Chat` button)** | Clears active memory back to `[SYSTEM_PROMPT]` and starts a new session while keeping older chats saved on disk. |
| **`/chats` (or Left Sidebar)** | Lists saved chats sorted by latest `updated` timestamp, showing title and last updated time. |
| **`/resume` (or Clicking a chat row)** | Restores that conversation's messages into active memory so the LLM remembers earlier turns. |
| **`/delete` (or Clicking `•••` → `Yes`)** | Deletes that chat's `.json` file from disk via `delete_chat()`. In the Web UI, a confirmation modal asks **Yes / No** before deleting. |

### Key design choices
- **Only user & assistant messages are persisted:** `SYSTEM_PROMPT` is never written to the JSON file; it is prepended in code on every load so prompt updates apply cleanly to old chats too.
- **Atomic safe writes:** `save_chat()` writes to `path + ".tmp"` first and replaces the real file in one step using `os.replace()`, preventing half-written or empty JSON files if interrupted.
- **Short-term per-session memory:** Each JSON file stores one conversation at a time (title derived from the first 40 characters of the first user message). Cross-chat long-term user profiling is not implemented yet.

---

## 📚 How RAG Works Here

RAG (Retrieval-Augmented Generation) finds relevant text from your private documents first and gives only those matching passages to the model so it answers from verified facts. Three separate components do three distinct jobs:

| Component | Job |
| :--- | :--- |
| **Embedding model (`nomic-ai/nomic-embed-text-v1.5`)** | Runs locally via `sentence-transformers` to convert text into numeric vectors. It does **not** perform any search. |
| **Python code + ChromaDB (`backend/rag.py`)** | Stores chunk vectors in an HNSW cosine index (`./chromadbStorage`), compares the query vector against stored chunks, and returns the top results. |
| **Chat model (`openai/gpt-oss-120b` on Groq)** | Reads the returned chunks (injected as a tool result) and writes a grounded, cited reply. The LLM never searches files directly. |

| Phase | When it runs | What happens |
| :--- | :--- | :--- |
| **Indexing** | Once at startup (when ChromaDB collection count is `0`) | `load_documents()` reads `.txt` files from `KnowledgeBase/` → `chunk_document()` splits on `\n\n` → `get_embedding()` encodes each chunk → `collection.upsert()` stores text, vectors, and metadata in ChromaDB. |
| **Querying** | Whenever the LLM calls `search_knowledge_base` | `search()` embeds the search query, queries ChromaDB (`collection.query`), converts cosine distance to similarity (`1.0 - distance`), and returns top passages with `[source #chunk_id]` tags. |

> 💡 **Tip:** Whenever you add a new tool, verify your `SYSTEM_PROMPT` in `simple_ai_assistant.py` so the instructions never discourage the model from picking the new tool.

---

## 🗂️ Knowledge Base

The sample knowledge base belongs to a fictional company, **Zorvex Technologies**, ensuring the LLM cannot answer from pre-training memory—it *must* retrieve from `backend/KnowledgeBase/`:

| File | Topic |
| :--- | :--- |
| `company_policy.txt` | General leave entitlements & standard office working hours |
| `leave_policy.txt` | Casual, earned, sick, maternity, paternity, and bereavement leave |
| `medical_policy.txt` | Health insurance coverage, claims, and extended medical leave |
| `hr_docs.txt` | Core hours, work-from-home rules, onboarding, appraisals, notice period |
| `hiring_process.txt` | Interview rounds, offer letters, referral bonus, joining steps |
| `tech_docs.txt` | Code reviews, git branching, deployments, on-call guidelines |
| `rca_docs.txt` | Incident root cause analysis report (`INC-4021`) |
| `travel_expense.txt` | Business trip reimbursements, flights, daily allowance, receipts |

### Adding your own documents
1. Add a new `.txt` file inside `backend/KnowledgeBase/`.
2. Write a heading line followed by paragraph text, separating each section with one blank line (`\n\n`) so each section becomes its own chunk.
3. Delete `backend/chromadbStorage/` and restart the backend—`index_documents()` will re-index all files automatically.

### Sample questions to try
- *"How many weeks of maternity leave do I get?"*
- *"How much is the daily allowance for domestic business trips?"*
- *"What was the root cause of INC-4021?"*
- *"What are the core working hours at Zorvex, and what time is it right now?"* *(Tests RAG + Time tools together!)*
- *"What is the company's policy on pet insurance?"* *(Tests honesty when info is missing from docs)*
- *"What is Python?"* *(General question—LLM answers directly without triggering RAG)*

---

## 🧪 Vector Database (ChromaDB)

Initially, this project stored embeddings in a flat JSON file (`backend/vector_store.json`) and looped over every chunk manually using NumPy cosine similarity.

1. **Learning prototype (`backend/Code Snippets/chroma_simple.py`):** A standalone script demonstrating `chromadb.PersistentClient`, cosine distance, and `upsert()` on sample chunks.
2. **Integrated into the main agent (`backend/rag.py`):** The main RAG pipeline was later upgraded from `vector_store.json` to **ChromaDB (`chromadb.PersistentClient`)** using `hnsw:space: cosine`. This gives fast HNSW approximate nearest-neighbour search, persistent disk storage in `chromadbStorage/`, and safe ID upserts without rewriting the tool interface in `tools.py`.

*(To run the standalone practice script directly from `backend/`: `python3 "Code Snippets/chroma_simple.py"`.)*

---

## 🔌 Standalone MCP Servers (`backend/mcp_servers/`)

**MCP (Model Context Protocol)** is an open standard that lets an AI application discover and invoke tools hosted in separate server processes. Alongside the main agent, this repo contains **3 standalone FastMCP servers** inside `backend/mcp_servers/`:

| Server File | Exposed Tools | Notes |
| :--- | :--- | :--- |
| `backend/mcp_servers/utilities.py` | `get_current_time()` | No input arguments (`utility-mcp`). |
| `backend/mcp_servers/weather_server.py` | `get_city_weather(city: str)` | Calls `wttr.in` (requires internet). |
| `backend/mcp_servers/KnowledgeBase/knowledgeBaseServer.py` | `search_knowledge_base(query: str)` | Self-contained server using its own copy of `rag.py` + ChromaDB. Returns top 2 chunks with `[source #chunk_id]` tags. |

> **Current status:** The main agent loop still calls tools via `backend/tools.py`. Connecting `simple_ai_assistant.py` directly as an MCP client to these servers is the next planned milestone.

### Testing the MCP servers with `mcp_client_test.py`

`backend/Code Snippets/mcp_client_test.py` acts as a lightweight async test client. You do not launch the server manually—`fastmcp.Client(Path(SERVER_FILE))` spawns the `.py` file as a subprocess, communicates over `stdio`, lists every tool's schema (`list_tools()`), and invokes it (`call_tool()`).

Edit lines 5–8 of `backend/Code Snippets/mcp_client_test.py` to switch which server you want to test, then run from the project root:

```bash
python3 "backend/Code Snippets/mcp_client_test.py"
```

| To test | `SERVER_FILE` | `SAMPLE_INPUTS` |
| :--- | :--- | :--- |
| **Utility server** | `"backend/mcp_servers/utilities.py"` | `{}` |
| **Weather server** | `"backend/mcp_servers/weather_server.py"` | `{"get_city_weather": {"city": "Delhi"}}` |
| **Knowledge Base server** | `"backend/mcp_servers/KnowledgeBase/knowledgeBaseServer.py"` | `{"search_knowledge_base": {"query": "How much is the daily allowance for domestic trips?"}}` |

### Rules for `stdio` MCP servers
A `stdio` MCP server communicates with its client over three standard OS pipes:

| Pipe | What travels through it | Safe for `print()`? |
| :--- | :--- | :--- |
| `stdin` | Incoming JSON-RPC requests from the client | N/A |
| `stdout` | Outgoing JSON-RPC protocol replies from the server | ❌ **No** — `print()` breaks protocol parsing |
| `stderr` | Diagnostic logs and notes for developers | ✅ **Yes** — Python's `logging` writes here by default |

Because of this rule, the MCP servers use Python's `logging` (`logger = logging.getLogger(__name__)`) instead of `print()`.

### Self-contained Knowledge Base MCP server
`backend/mcp_servers/KnowledgeBase/` keeps its own copy of `rag.py` right beside `knowledgeBaseServer.py` so `from rag import search` works cleanly without depending on the parent agent directory.

---

## 🛠️ Available Tools & Adding Your Own

`backend/tools.py` exposes **3 tools** to the main assistant:

| Tool | What it does |
| :--- | :--- |
| `get_current_time` | Returns the current local date and time (`%Y %m %d %H %M %S`). |
| `get_city_weather(city)` | Fetches live one-line city weather from the free `wttr.in` service. |
| `search_knowledge_base(query)` | Searches `KnowledgeBase/` via ChromaDB and returns top 2 matching chunks labelled with `[source #chunk_id]`. |

### ➕ Add your own tool (3 steps in `backend/tools.py`)
1. **Write the Python function** in `backend/tools.py`.
2. **Add its JSON schema** inside the `TOOLS` list (`name`, clear `description`, `parameters`, `required`).
3. **Register it** inside `FUNCTION_NAME_TO_FUNCTION_MAP`.

*(Always write a clear `description`—that is what the LLM reads to decide when to pick your tool!)*

---

## ⚡ Quick Start

### Prerequisites
- **Python 3.10+**
- **Node.js 18+ & npm** (for the React Web UI)
- **Groq API Key** (free tier at [console.groq.com](https://console.groq.com)) — *or local [Ollama](https://ollama.com/download) if switching back via `.env`*.

### 1. Clone and set up the Python environment
```bash
git clone https://github.com/Ravikant-1965/simple_ai_assitant.git
cd "simple_ai_assitant"

python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

cd backend
pip install -r requirements.txt
```
*(Optional for MCP experiments: `pip install fastmcp`.)*

### 2. Add `backend/.env`
Create `backend/.env` using the configuration template below.

### 3. Run the Full-Stack App (Backend + Frontend)

**Terminal 1 — Start FastAPI Backend:**
```bash
cd backend
uvicorn main:app --reload --port 8000
```
> ⏳ **First startup:** `SentenceTransformer` downloads `nomic-ai/nomic-embed-text-v1.5` (~250 MB) once and indexes all 8 `.txt` files from `KnowledgeBase/` into `backend/chromadbStorage/`. Later starts load straight from disk.

**Terminal 2 — Start React Frontend:**
```bash
cd frontend
npm install
npm run dev
```
Open **[http://localhost:5173](http://localhost:5173)** in your browser.

### 4. (Optional) Run in Terminal CLI Mode Only
```bash
cd backend
python3 simple_ai_assistant.py
```
Type `exit`, `quit`, or `bye` to stop. CLI commands: `/new`, `/chats`, `/resume`, `/delete`.

> 📂 **Working directory note:** Run `uvicorn` and `simple_ai_assistant.py` from inside `backend/` so relative paths in `backend/.env` (`KB_FOLDER=KnowledgeBase`, `CHAT_FOLDER=chat_history`, `./chromadbStorage`) resolve cleanly.

---

## ⚙️ Configuration (`backend/.env`)

| Variable | Meaning |
| :--- | :--- |
| `BASE_URL` | OpenAI-compatible inference URL. Default for Groq: `https://api.groq.com/openai/v1` (or `http://127.0.0.1:11434/v1` for Ollama). |
| `API_KEY` | Your Groq API key (or any dummy string if using local Ollama). |
| `MODEL` | Chat model supporting tool calling (e.g., `openai/gpt-oss-120b` on Groq, or `qwen3:4b` on Ollama). |
| `DEBUG` | Set to `True` (capital `T`) to print step-by-step `LOG:` traces and RAG similarity scores. |
| `EMBED_MODEL` | Local HuggingFace embedding model ID (`nomic-ai/nomic-embed-text-v1.5`). |
| `KB_FOLDER` | Folder containing `.txt` files to index (`KnowledgeBase`). |
| `CHAT_FOLDER` | Folder where saved chat `.json` files are stored (`chat_history`). |

```env
# --- Active Cloud LLM (Groq) ---
BASE_URL=https://api.groq.com/openai/v1
API_KEY=your_groq_api_key_here
MODEL=openai/gpt-oss-120b
DEBUG=False

# --- Local Embeddings & Storage ---
EMBED_MODEL=nomic-ai/nomic-embed-text-v1.5
KB_FOLDER=KnowledgeBase
CHAT_FOLDER=chat_history
```

> 💡 Keep `NAME=value` format with no quotes or spaces around `=`, and restart the server after editing `.env`.

---

## 📁 Project Structure

```text
Simple AI assistant/
├── assets/
│   └── demo.svg                        # Animated SVG demo rendered in README
├── backend/
│   ├── main.py                         # FastAPI server, CORS middleware & /api/* endpoints
│   ├── simple_ai_assistant.py          # Streaming loop, MAX_STEPS agentic loop, CLI & web generators
│   ├── tools.py                        # Tool functions, TOOLS JSON schemas & execute_tool_call()
│   ├── rag.py                          # Chunking, SentenceTransformer embeddings & ChromaDB search()
│   ├── memory.py                       # Atomic JSON save_chat(), load_chat(), list_chats(), delete_chat()
│   ├── mcp_servers/                    # Standalone FastMCP servers (not yet wired to main agent)
│   │   ├── utilities.py                # get_current_time()
│   │   ├── weather_server.py           # get_city_weather()
│   │   └── KnowledgeBase/
│   │       ├── knowledgeBaseServer.py  # search_knowledge_base() MCP server
│   │       └── rag.py                  # Self-contained copy of rag.py
│   ├── KnowledgeBase/                  # 8 Zorvex Technologies .txt policy & technical documents
│   ├── Code Snippets/                  # Practice & test scripts (chroma_simple.py, mcp_client_test.py, stream tests)
│   ├── Utilities/
│   │   └── utilities.py                # Conditional DEBUG log() helper
│   ├── chromadbStorage/                # Persistent ChromaDB HNSW vector store on disk
│   ├── chat_history/                   # Saved chat JSON files (one file per conversation)
│   ├── requirements.txt                # Python dependencies
│   └── .env                            # API keys & settings (git-ignored)
├── frontend/
│   ├── src/
│   │   ├── App.jsx                     # Root state coordinator (chat window + sidebar refresh)
│   │   ├── App.css
│   │   ├── main.jsx
│   │   └── components/
│   │       ├── Sidebar.jsx             # Saved chat list, "+ New Chat", resume & delete confirmation modal
│   │       ├── Sidebar.css
│   │       ├── ChatInput.jsx           # ReadableStream token reader & input bar
│   │       ├── ChatInput.css
│   │       ├── ChatMessages.jsx        # Auto-scrolling chat history view
│   │       ├── ChatMessages.css
│   │       ├── ChatMessage.jsx         # User/bot bubble with react-markdown rendering
│   │       └── ChatMessage.css
│   ├── vite.config.js                  # Dev server config (Cache-Control: no-store)
│   └── package.json
├── .gitignore
└── README.md
```

---

## ⚠️ Honest Limitations

- **Unbounded chat history:** Resumed conversations keep appending turns without trimming older messages, so very long sessions can eventually hit the model's context limit.
- **Plain-text chat files:** Conversations in `backend/chat_history/` (including tool outputs) are saved as unencrypted JSON files, and the first 40 characters of your first prompt become the visible title.
- **Single-session memory:** Memory works per conversation only—the assistant does not recall facts across separate chat files.
- **Concurrent writes & global state in web mode:** `simple_ai_assistant.py` holds `messages` and `chat_file_path` as module-level globals, so simultaneous users hitting the FastAPI backend would share one active conversation state.
- **Stale vector index on document edits:** `index_documents()` only embeds documents when `collection.count() == 0`. If you edit or add files inside `KnowledgeBase/`, delete `backend/chromadbStorage/` so it rebuilds on next startup.
- **No similarity score threshold & basic chunking:** `search()` always returns `top_k` results even if no chunk matches closely, and splitting by `\n\n` assumes documents are formatted cleanly in blank-line sections. Pure vector search can also miss exact error codes or IDs where hybrid keyword + vector search would help.
- **Free weather API dependency:** `get_city_weather` depends on `wttr.in`, which requires internet access and can occasionally timeout or go down.
- **Duplicated `rag.py` & path caveats in standalone MCP KB server:** `backend/mcp_servers/KnowledgeBase/rag.py` is a separate copy of `backend/rag.py`, and uses relative paths (`KB_FOLDER`, `./chromadbStorage`) unless anchored to `backend/`. Also note that `knowledgeBaseServer.py` passes `show_progress=False` to `mcp.run()` instead of `show_banner=False`, and main agent integration with MCP clients is still pending.
- **Security of MCP servers:** Running an MCP server launches local Python code with your user permissions—always review any third-party MCP server before connecting it.

---

🙌 If you found this project useful or learned something from building it step by step, a ⭐ on GitHub is always appreciated!
