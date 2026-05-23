import json
from pathlib import Path
from langchain_core.messages import HumanMessage, SystemMessage
from agents.mailwatch.agent.state import EmailState
from shared.llm import get_llm

PROMPT = (Path(__file__).parent.parent.parent / "prompts" / "classify.txt").read_text()


def classify_emails(state: EmailState) -> dict:
    llm = get_llm()
    classified = []

    for email in state["emails"]:
        messages = [
            SystemMessage(content=PROMPT),
            HumanMessage(content=(
                f"From: {email['from_address']}\n"
                f"Subject: {email['subject']}\n"
                f"Body:\n{email['body'][:1500]}"
            )),
        ]

        response = llm.invoke(messages)

        try:
            result = json.loads(response.content)
            category = result.get("category", "unclear")
            reason = result.get("reason", "Could not determine category.")
        except (json.JSONDecodeError, AttributeError):
            category = "unclear"
            reason = "LLM returned an unexpected response format."

        classified.append({**email, "category": category, "category_reason": reason})

    return {"emails": classified}
