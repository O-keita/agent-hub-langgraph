from agents.mailwatch.tools.gmail import send_email, mark_as_read
from agents.mailwatch.agent.state import EmailState


def send_replies(state: EmailState) -> dict:
    sent_ids = []
    errors = []

    approved = [d for d in state["drafts"] if d["status"] in ("accepted", "edited")]

    for draft in approved:
        try:
            sent_id = send_email(
                to=draft["to"],
                subject=draft["subject"],
                body=draft["draft_body"],
                thread_id=draft["thread_id"],
            )
            sent_ids.append(sent_id)
            mark_as_read(draft["email_id"])
        except Exception as e:
            errors.append({
                "email_id": draft["email_id"],
                "node": "send_replies",
                "message": str(e),
            })

    return {"sent_ids": sent_ids, "errors": errors}
