from pathlib import Path
from langchain_core.messages import HumanMessage, SystemMessage
from agents.mailwatch.agent.state import EmailState
from shared.llm import get_llm

PROMPT = (Path(__file__).parent.parent.parent / "prompts" / "draft.txt").read_text()


def draft_replies(state: EmailState) -> dict:
    llm = get_llm()
    drafts = []

    reply_emails = [e for e in state["emails"] if e["category"] == "needs_reply"]

    for email in reply_emails:
        messages = [
            SystemMessage(content=PROMPT),
            HumanMessage(content=(
                f"From: {email['from_address']}\n"
                f"Subject: {email['subject']}\n"
                f"Body:\n{email['body'][:2000]}"
            )),
        ]

        response = llm.invoke(messages)

        drafts.append({
            "email_id": email["id"],
            "thread_id": email["thread_id"],
            "to": email["from_address"],
            "subject": f"Re: {email['subject']}",
            "draft_body": response.content,
            "status": "pending",
        })

    return {"drafts": drafts}
