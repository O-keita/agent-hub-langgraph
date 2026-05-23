# Mailwatch Agent

An autonomous email monitoring agent that runs twice daily, classifies your inbox, generates an actionable report, drafts replies, and waits for your approval before sending anything.

## What It Does

1. **Fetches** unread emails from the past 12 hours (configurable)
2. **Classifies** each email — does it need a reply, and why?
3. **Generates a report** — a structured summary of your inbox including classification reasoning for every email
4. **Drafts replies** — only for emails that genuinely need one
5. **Pauses for human review** — you read the report, review each draft, and decide: accept, edit with AI instructions, or reject
6. **Sends** only what you approved and marks those emails as read in Gmail

The agent never sends anything without your explicit sign-off. The human-in-the-loop interrupt is not optional — it is the design.

## Email Classification

The agent uses the LLM to classify each email into one of four categories:

| Category | Description |
|---|---|
| `needs_reply` | A human sent this and expects a response |
| `informational` | FYI content — newsletters, receipts, read-only updates |
| `automated` | System-generated messages, no reply expected |
| `unclear` | LLM was not confident — flagged in the report for your attention |

Every classification includes a **reason** — a one-sentence explanation of why the email was placed in that category. These reasons appear in the report so you understand the agent's logic, not just its conclusion.

## The Report

The report is the central artifact of each run. It contains:

- A high-level summary of the inbox (volume, priorities, anything urgent)
- A per-email breakdown: sender, subject, category, and reason for that category
- Drafts appended inline for `needs_reply` emails, ready for review

## Graph Architecture

```
[fetch_emails]
      ↓
[classify_emails]       ← LLM assigns category + reason to each email
      ↓
[generate_report]       ← LLM synthesizes report from emails + classifications
      ↓
[draft_replies]         ← LLM drafts a reply for each needs_reply email
      ↓
   [INTERRUPT]          ← graph pauses here, human reviews everything
      ↓
[human_review]          ← human decisions applied to state (accept/edit/reject)
      ↓
[send_replies]          ← only approved replies are sent
```

### Why Each Node is Separate

- **`fetch_emails`** — isolated so Gmail can be swapped for any other email provider without touching the rest of the graph
- **`classify_emails`** — classification is its own LLM call with its own prompt, separate from drafting; this lets you tune classification quality independently
- **`generate_report`** — reads the full classified email list; having this as its own node means you can regenerate the report without re-fetching or re-classifying
- **`draft_replies`** — only processes `needs_reply` emails; skipping classification failures here keeps the graph clean
- **`human_review`** — no LLM call, pure state transformation; separating it makes the human's role explicit in the graph
- **`send_replies`** — isolated so send failures are recorded in state without crashing the graph

## State Shape

```
EmailState
├── emails[]
│   ├── id
│   ├── thread_id
│   ├── from_address
│   ├── subject
│   ├── body
│   ├── date
│   ├── category           (set by classify_emails)
│   └── category_reason    (set by classify_emails)
│
├── report                 (set by generate_report)
│
├── drafts[]
│   ├── email_id
│   ├── thread_id
│   ├── to
│   ├── subject
│   ├── draft_body
│   └── status             (pending → accepted | edited | rejected)
│
├── sent_ids[]             (accumulated, set by send_replies)
└── errors[]               (accumulated across all nodes)
```

## Project Structure

```
mailwatch/
├── agent/
│   ├── state.py               # EmailState TypedDict definition
│   ├── graph.py               # graph builder and compiler
│   └── nodes/
│       ├── fetch_emails.py
│       ├── classify_emails.py
│       ├── generate_report.py
│       ├── draft_replies.py
│       ├── human_review.py
│       └── send_replies.py
│
├── tools/
│   └── gmail.py               # Gmail API wrapper (fetch, send, mark as read)
│
├── prompts/
│   ├── classify.txt           # classification prompt template
│   ├── report.txt             # report generation prompt template
│   └── draft.txt              # reply drafting prompt template
│
├── scheduler/
│   └── cron.py                # twice-daily trigger (APScheduler) — planned
│
├── tests/                     # planned
│
├── main.py                    # entry point
└── README.md
```

## Setup

### Prerequisites

- Python 3.11+
- A Groq API key ([console.groq.com](https://console.groq.com))
- Gmail API credentials (Google Cloud Console) — see [Getting Started](../../docs/getting-started.md)

### Environment Variables

Copy `.env.example` at the repo root to `.env` and fill in:

```
GROQ_API_KEY=...
GROQ_MODEL=llama-3.3-70b-versatile
GMAIL_CREDENTIALS_PATH=credentials.json
GMAIL_ADDRESS=you@gmail.com
EMAIL_LOOKBACK_HOURS=12
```

### Run

```bash
# From repo root
python -m agents.mailwatch.main
```

The agent runs fetch → classify → report → draft, then pauses. The terminal displays the full report and each draft for review. For each draft you choose:
- **[a] Accept** — send as-is
- **[e] Edit** — type instructions, the AI regenerates the draft, then sends
- **[r] Reject** — skip this draft, nothing is sent

After your decisions the graph resumes, sends approved replies, and marks those emails as read in Gmail.

## Checkpointing

The graph uses `MemorySaver` by default — state lives in RAM. If the process restarts before you complete the human review step, the run is lost. To persist state across restarts, swap `MemorySaver` for `SqliteSaver` in `agent/graph.py`. This is a one-line change.

## Observability

Set these environment variables to enable LangSmith tracing:

```
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=...
LANGCHAIN_PROJECT=agent-hub-mailwatch
```

Every graph run will appear in your LangSmith dashboard with full node-by-node traces.
