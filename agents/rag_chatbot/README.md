# RAG Chatbot Agent

A retrieval-augmented generation (RAG) chatbot that can be deployed for any company or educational institution. Upload your documents once, then let users ask questions in natural language — the agent retrieves the most relevant content and generates grounded answers.

## What It Does

1. **Ingests documents** — PDF, DOCX, TXT, Markdown, or web URLs
2. **Chunks and embeds** — splits documents into overlapping chunks, converts to vectors
3. **Stores per company** — each company gets its own isolated collection in ChromaDB
4. **Answers questions** — retrieves the top relevant chunks, generates a grounded answer
5. **Cites sources** — every answer includes which documents it came from
6. **Remembers context** — conversation history is maintained per session

The agent never answers from outside the uploaded documents. If the answer is not in the knowledge base, it says so clearly.

## Architecture

```
POST /ingest (company_id + files)
        ↓
loader factory          ← detects file type, picks right loader
        ↓
text splitter           ← chunks with overlap to preserve context
        ↓
embedding model         ← sentence-transformers/all-MiniLM-L6-v2
        ↓
ChromaDB collection     ← one collection per company_id

POST /chat (company_id + question + session_id + history)
        ↓
embed question          ← same model as ingestion
        ↓
vector similarity search ← top-k chunks from company's collection
        ↓
LLM (Groq)              ← generates answer grounded in retrieved chunks
        ↓
{"answer": "...", "sources": [...]}
```

## Project Structure

```
rag_chatbot/
├── api/
│   ├── main.py                # FastAPI app — mounts all routes
│   └── routes/
│       ├── chat.py            # POST /chat
│       └── ingest.py          # POST /ingest
│
├── ingestion/
│   ├── pipeline.py            # orchestrates load → chunk → embed → store
│   └── loaders/
│       ├── factory.py         # detects file type, returns right loader
│       ├── pdf.py
│       ├── docx.py
│       ├── txt.py
│       ├── markdown.py
│       └── web.py
│
├── retrieval/
│   ├── retriever.py           # fetches relevant chunks from vector store
│   └── chain.py               # retriever + LLM + history = answer
│
├── tools/
│   └── vector_store.py        # all ChromaDB operations
│
├── prompts/
│   └── answer.txt             # system prompt for the answering LLM
│
├── static/
│   └── index.html             # built-in web UI
│
├── config.py                  # all environment variables
├── main.py                    # entry point — starts the server
└── README.md
```

## Supported Document Types

| Format | Extension |
|---|---|
| PDF | `.pdf` |
| Word Document | `.docx` |
| Plain Text | `.txt` |
| Markdown | `.md` |
| Web Page | `http://` or `https://` URL |

## API Endpoints

### `POST /ingest`
Upload documents for a company.

**Request:** `multipart/form-data`
- `company_id` (string) — unique identifier for the company
- `files` (file[]) — one or more documents to ingest

**Response:**
```json
{
  "company_id": "greenwood-school",
  "chunks_stored": 142,
  "sources_processed": 3,
  "errors": []
}
```

---

### `POST /chat`
Ask a question against a company's knowledge base.

**Request:** `application/json`
```json
{
  "company_id": "greenwood-school",
  "question": "What is the refund policy?",
  "session_id": "uuid-here",
  "history": [
    {"role": "user", "content": "Hello"},
    {"role": "assistant", "content": "Hi, how can I help?"}
  ]
}
```

**Response:**
```json
{
  "answer": "According to the student handbook, refunds are processed within 30 days...",
  "sources": ["student-handbook.pdf"],
  "session_id": "uuid-here"
}
```

`history` is optional — omit it or pass `[]` for the first message. The caller manages history client-side and sends it with each request.

---

### `GET /`
Opens the built-in web UI.

### `GET /health`
Returns `{"status": "ok"}` — used by load balancers and deployment platforms.

### `GET /docs`
FastAPI's automatic interactive API documentation. Test all endpoints directly in the browser.

## Setup

### Prerequisites

- Python 3.11+
- A Groq API key ([console.groq.com](https://console.groq.com))
- A Hugging Face account ([huggingface.co](https://huggingface.co)) — free, for the embedding model

### Environment Variables

Add to your `.env` at the repo root:

```
GROQ_API_KEY=your_groq_key
GROQ_MODEL=llama-3.3-70b-versatile

EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
HF_TOKEN=your_huggingface_token

CHROMA_PATH=./chroma_db
CHUNK_SIZE=500
CHUNK_OVERLAP=50
TOP_K=5
```

### Install Dependencies

```bash
venv/bin/python -m pip install -r requirements.txt
```

### Run

```bash
# Always from the repo root
venv/bin/python -m agents.rag_chatbot.main
```

Server starts at `http://localhost:8000`.

Open `http://localhost:8000` for the web UI or `http://localhost:8000/docs` for the API explorer.

## The "Any Company" Design

Every request carries a `company_id`. That string becomes the name of a ChromaDB collection. Each company's documents are completely isolated — retrieval for `greenwood-school` never touches `acme-corp`'s data.

A developer deploying this for a new client does two things:
1. `POST /ingest` with their `company_id` and documents
2. `POST /chat` with the same `company_id` on every user message

No configuration files, no code changes, no restarts needed.

## Checkpointing

ChromaDB stores vector data on disk at `CHROMA_PATH` (`./chroma_db` by default). Data persists across server restarts. The `chroma_db/` folder is gitignored — it is machine-specific and should not be committed.

## Observability

Enable LangSmith tracing by adding to `.env`:

```
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your_langsmith_key
LANGCHAIN_PROJECT=agent-hub-rag-chatbot
```
