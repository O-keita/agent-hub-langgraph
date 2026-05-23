# Getting Started

This guide walks you through setting up the repo and running your first agent.

---

## Prerequisites

- Python 3.11 or higher
- A [Groq API key](https://console.groq.com) — free tier is sufficient
- Git

---

## 1. Clone and Install

```bash
git clone https://github.com/your-username/agent-hub-langgraph.git
cd agent-hub-langgraph

python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

---

## 2. Configure Environment Variables

```bash
cp .env.example .env
```

Open `.env` and fill in at minimum:

```
GROQ_API_KEY=your_key_here
```

All available variables are documented in `.env.example` with explanations.

---

## 3. Gmail Setup

Gmail access requires OAuth2 credentials from Google Cloud Console.

1. Go to [Google Cloud Console](https://console.cloud.google.com) and create a new project
2. Go to **APIs & Services → Library** → search **Gmail API** → Enable it
3. Go to **Google Auth Platform → OAuth consent screen**
   - App name: anything (e.g. `MailWatch`)
   - Audience: **External**
   - Under **Data Access** → **Add or remove scopes** → select `gmail.modify`
   - Under **Audience** → **Add test users** → add your Gmail address
4. Go to **Clients → Create OAuth client ID**
   - Application type: **Desktop app**
   - Download the JSON → save as `credentials.json` in the repo root
5. Add to `.env`:
   ```
   GMAIL_CREDENTIALS_PATH=credentials.json
   GMAIL_TOKEN_PATH=token.json
   GMAIL_ADDRESS=you@gmail.com
   ```

On first run a browser window opens asking you to authorize access. Click **Continue** past the "Google hasn't verified this app" warning — this is expected for apps in testing mode. After authorization, `token.json` is saved and reused silently on all future runs.

> **Note:** `credentials.json` and `token.json` are both in `.gitignore`. Never commit them.

---

## 4. Run the Mailwatch Agent

```bash
# Always run from the repo root using the module flag
python -m agents.mailwatch.main
```

The agent will:
1. Fetch unread emails from the past 12 hours
2. Classify each one and generate a report
3. Draft replies for emails that need them
4. **Pause and display the report + drafts in the terminal**
5. Wait for your input: accept, edit, or reject each draft
6. Send the approved replies

---

## 5. Enable LangSmith Tracing (optional but recommended)

LangSmith gives you a visual trace of every graph run — which nodes executed, what state looked like at each step, and how long each LLM call took.

1. Create a free account at [smith.langchain.com](https://smith.langchain.com)
2. Copy your API key
3. Add to `.env`:

```
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your_langsmith_key
LANGCHAIN_PROJECT=agent-hub-mailwatch
```

Every run will now appear in your LangSmith dashboard automatically.

---

## Project Structure Overview

```
agent-hub-langgraph/
├── agents/
│   └── mailwatch/         # email monitoring agent
├── shared/                # LLM factory, logging, config
├── docs/                  # this folder
├── .env.example           # environment variable template
└── requirements.txt
```

See [architecture.md](./architecture.md) for the reasoning behind every structural decision.
