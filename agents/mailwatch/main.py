import uuid
from langchain_core.messages import HumanMessage, SystemMessage
from agents.mailwatch.agent.graph import graph
from shared.llm import get_llm


def display_report(state: dict) -> None:
    print("\n" + "=" * 60)
    print("MAILWATCH REPORT")
    print("=" * 60)
    print(state.get("report", "No report generated."))
    print("=" * 60 + "\n")


def _regenerate_draft(draft: dict, instructions: str) -> str:
    llm = get_llm()
    messages = [
        SystemMessage(content=(
            "You are an email assistant. You wrote a draft reply and the user wants changes. "
            "Apply their instructions and return only the updated email body. "
            "No subject line, no greeting header, no explanation — just the reply text."
        )),
        HumanMessage(content=(
            f"Original draft:\n{draft['draft_body']}\n\n"
            f"User instructions: {instructions}"
        )),
    ]
    response = llm.invoke(messages)
    return response.content


def review_drafts(state: dict) -> list[dict]:
    drafts = state.get("drafts", [])

    if not drafts:
        print("No emails require a reply.\n")
        return []

    print(f"Found {len(drafts)} draft(s) to review.\n")
    updated_drafts = []

    for i, draft in enumerate(drafts, start=1):
        print(f"── Draft {i} of {len(drafts)} " + "─" * 35)
        print(f"To      : {draft['to']}")
        print(f"Subject : {draft['subject']}")
        print(f"\n{draft['draft_body']}\n")

        while True:
            choice = input("[a] Accept  [e] Edit  [r] Reject → ").strip().lower()

            if choice == "a":
                updated_drafts.append({**draft, "status": "accepted"})
                print("✓ Accepted\n")
                break

            elif choice == "e":
                instructions = input("Instructions for AI (e.g. 'make it shorter, ask where he is from') → ").strip()
                print("\nRegenerating draft...\n")
                regenerated = _regenerate_draft(draft, instructions)
                print(f"{regenerated}\n")
                updated_drafts.append({
                    **draft,
                    "draft_body": regenerated,
                    "status": "edited",
                })
                print("✓ Updated\n")
                break

            elif choice == "r":
                updated_drafts.append({**draft, "status": "rejected"})
                print("✗ Rejected\n")
                break

            else:
                print("Please enter a, e, or r.")

    return updated_drafts


def run():
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}

    print("\nMailWatch starting...")
    print(f"Thread ID: {thread_id}\n")

    # ── Phase 1: Run graph until interrupt ────────────────────
    for event in graph.stream({}, config, stream_mode="values"):
        last_state = event

    # ── Phase 2: Human review ─────────────────────────────────
    display_report(last_state)
    updated_drafts = review_drafts(last_state)

    if updated_drafts:
        graph.update_state(config, {"drafts": updated_drafts})

    # ── Phase 3: Resume graph ─────────────────────────────────
    print("\nSending approved replies...")

    for event in graph.stream(None, config, stream_mode="values"):
        last_state = event

    # ── Phase 4: Results ──────────────────────────────────────
    print("\n" + "=" * 60)
    print("RUN COMPLETE")
    print("=" * 60)
    print(f"Sent    : {len(last_state.get('sent_ids', []))} email(s)")
    print(f"Errors  : {len(last_state.get('errors', []))}")

    if last_state.get("errors"):
        print("\nErrors:")
        for err in last_state["errors"]:
            print(f"  - Email {err['email_id']} in {err['node']}: {err['message']}")

    print("=" * 60 + "\n")


if __name__ == "__main__":
    run()
