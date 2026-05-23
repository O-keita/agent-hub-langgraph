# Architecture Decisions

This document records the key design decisions made for this repo and why they were made. It is a living document — updated as the architecture evolves.

---

## 1. Why LangGraph over a simple LangChain chain

LangGraph models execution as a directed graph with persistent state. This enables two things a linear chain cannot do:

- **Cycles** — a node can loop back to a previous node (e.g. retry on failure, ask the LLM to revise a draft)
- **Interrupts** — the graph can pause mid-execution, save its state, and wait for a human decision before continuing

For agents that interact with the real world (send emails, create calendar events), the interrupt pattern is not a nice-to-have — it is the control mechanism that prevents the agent from acting on bad outputs.

---

## 2. One repo, multiple self-contained agents

Each agent lives in `agents/<name>/` and is fully self-contained with its own `README.md`, `main.py`, `tests/`, and internal structure. Agents do not import from each other.

**Why:** Agents have different schedules, different dependencies, and different failure modes. Keeping them self-contained means one agent breaking does not affect another. It also means any agent can be extracted into its own repo with no refactoring.

**The shared/ rule:** Code only moves to `shared/` when two or more agents actively need it. Nothing is abstracted in anticipation of future reuse.

---

## 3. Classification as its own node

Email classification (does this need a reply?) is a separate LangGraph node with its own LLM call and its own prompt, not folded into the report or drafting step.

**Why:** Classification quality and drafting quality need to be tuned independently. If the agent is misclassifying emails, you fix `classify.txt` without touching the drafting prompt. If drafts are poor quality, you fix `draft.txt` without re-evaluating classification. Mixing them into one LLM call would couple two concerns that have different failure modes.

---

## 4. Classification includes a reason, not just a label

Every email gets a `category` and a `category_reason`. The reason appears in the report.

**Why:** A label tells you what the agent decided. A reason tells you why. Without reasons, you cannot evaluate whether the agent's logic is sound, and you cannot catch subtle misclassifications. The reason also makes the report genuinely informative — a human reading the report understands the agent's thinking, not just its outputs.

---

## 5. Single interrupt point after drafting

The graph has one interrupt point: after all drafts are ready. The human reviews the full report and all drafts in one session, then the graph continues.

**Why:** Multiple interrupt points (one per email) would mean 10 emails = 10 separate resume-review cycles. A single interrupt keeps the human-in-the-loop experience coherent — you see the full picture at once, make all your decisions, then send. This matches how humans actually process email.

---

## 6. Prompts as text files, not hardcoded strings

All LLM prompts live in `prompts/*.txt`, not in Python files.

**Why:** Prompts are not code — they are content. They get iterated on frequently, they benefit from being readable without a Python interpreter, and they should be version-controlled on their own terms. Keeping them in `.txt` files also means prompt improvements do not require touching the graph logic.

---

## 7. Tools layer between nodes and external services

Nodes do not call Gmail directly. They call functions in `tools/gmail.py`, which wraps the Gmail API.

**Why:** This is the adapter pattern. The graph describes *what* to do (fetch emails, send a reply). The tools layer describes *how* to do it using a specific service. When you migrate from Gmail to a different email provider, you rewrite `tools/gmail.py` — the graph nodes are untouched.

---

## 8. Errors captured in state, not raised as exceptions

When a node encounters a recoverable error (e.g. one email fails to send), it appends to `state["errors"]` and continues. The graph does not crash.

**Why:** In a multi-step agent run, a single failure should not discard all prior work. By collecting errors in state, the agent can complete as much of its job as possible and surface all failures together at the end. This is how production systems handle partial failures.

---

## 10. Edit means "instruct the AI to regenerate", not "type it yourself"

When a human chooses to edit a draft, they provide *instructions* to the AI ("make it shorter", "ask where he is from"). The AI regenerates the draft based on those instructions and the original draft. The human sees the result immediately.

**Why:** The value of an AI assistant is not to hand you a text box — it is to do the work. If editing meant typing the entire reply manually, there would be no point having a draft in the first place. The regeneration loop keeps the human in control of the direction without removing the AI from the loop.

---

## 9. MemorySaver now, SqliteSaver later

The checkpointer is `MemorySaver` during development. State lives in RAM and is lost on restart.

**Why:** `MemorySaver` has zero configuration overhead and is correct for local development. When the agent needs to survive restarts (e.g. long human review sessions, scheduled runs), the swap to `SqliteSaver` is a one-line change in `graph.py`. The architecture anticipates this swap without requiring it upfront.
