from pathlib import Path
from langchain_core.messages import HumanMessage, SystemMessage
from agents.mailwatch.agent.state import EmailState
from shared.llm import get_llm

PROMPT = (Path(__file__).parent.parent.parent / "prompts" / "report.txt").read_text()


def generate_report(state: EmailState) -> dict:
    llm = get_llm()

    email_summaries = []
    for email in state["emails"]:
        email_summaries.append(
            f"- From: {email['from_address']}\n"
            f"  Subject: {email['subject']}\n"
            f"  Category: {email['category']}\n"
            f"  Reason: {email['category_reason']}"
        )

    emails_block = "\n\n".join(email_summaries)

    messages = [
        SystemMessage(content=PROMPT),
        HumanMessage(content=f"Here are the emails from the last monitoring window:\n\n{emails_block}"),
    ]

    response = llm.invoke(messages)
    return {"report": response.content}
