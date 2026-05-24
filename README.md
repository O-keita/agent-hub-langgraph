# Agent Hub — LangGraph

A portfolio of specialized AI agents built with [LangGraph](https://github.com/langchain-ai/langgraph), each designed around a real-world automation task. Every agent is self-contained, observable, and includes a human-in-the-loop control point.

## Why LangGraph

LangGraph models agents as directed graphs — nodes are actions, edges are transitions, and the graph can pause mid-execution and wait for a human decision before continuing. This makes it the right tool for agents that should not act fully autonomously, where human oversight is part of the design.

## Agents

| Agent | Description | Status |
|---|---|---|
| [mailwatch](./agents/mailwatch/) | Monitors your inbox twice daily, classifies emails, generates a report, drafts replies, and waits for your approval before sending | Complete |
| [rag-chatbot](./agents/rag_chatbot/) | Deploy a knowledge-base chatbot for any company — ingest documents, answer questions grounded in your content, cite sources | Complete |

## Repository Structure

```
agent-hub-langgraph/
│
├── agents/                    # one folder per agent, fully self-contained
│   └── mailwatch/
│
├── shared/                    # code shared across all agents
│   └── llm.py                 # LLM client factory (swap providers in one place)
│
├── docs/                      # architecture decisions and guides
│   ├── architecture.md
│   └── getting-started.md
│
├── .env.example               # required environment variables (copy to .env)
├── requirements.txt
└── README.md
```

## Architecture Principles

**Each agent is self-contained.** An agent folder has its own `README.md`, `tests/`, `main.py`, and internal structure. You can understand or extract any single agent without reading the rest of the repo.

**Shared code is earned, not assumed.** Code only moves to `shared/` when two or more agents need it. Nothing is abstracted prematurely.

**Human-in-the-loop by design.** Every agent in this repo has at least one interrupt point — a moment where the graph pauses, presents its work to a human, and waits for a decision before acting.

**Prompts are not code.** LLM prompts live in `.txt` files, not hardcoded strings. They can be read, versioned, and improved independently of the code that calls them.

**Observability from day one.** Errors are captured in state, not swallowed. LangSmith tracing is supported out of the box via environment variables.

## Getting Started

```bash
# 1. Clone the repo
git clone https://github.com/your-username/agent-hub-langgraph.git
cd agent-hub-langgraph

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables
cp .env.example .env
# Edit .env and fill in your keys

# 5. Run an agent
python -m agents.mailwatch.main
```

See each agent's own `README.md` for agent-specific setup and usage.

## Tech Stack

| Layer | Tool |
|---|---|
| Agent orchestration | LangGraph |
| LLM provider | Groq (llama-3.3-70b) |
| LLM framework | LangChain |
| State checkpointing | LangGraph Checkpointer |
| Email access | Gmail API (Google OAuth2) |
| Scheduling | APScheduler (planned) |
| Observability | LangSmith |

## Roadmap

- [x] Repo architecture and documentation
- [x] `shared/llm.py` — LLM factory (Groq)
- [x] `shared/embeddings.py` — embedding factory (HuggingFace)
- [x] `mailwatch` — email monitoring and reply agent
- [x] `rag-chatbot` — multi-company RAG chatbot with REST API
- [ ] `mailwatch` — scheduler (twice-daily cron)
- [ ] `calendar-sync` — meeting scheduling agent

---

Built to learn. Designed to scale.
