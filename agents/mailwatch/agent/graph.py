from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from agents.mailwatch.agent.state import EmailState
from agents.mailwatch.agent.nodes.fetch_emails import fetch_emails
from agents.mailwatch.agent.nodes.classify_emails import classify_emails
from agents.mailwatch.agent.nodes.generate_report import generate_report
from agents.mailwatch.agent.nodes.draft_replies import draft_replies
from agents.mailwatch.agent.nodes.human_review import human_review
from agents.mailwatch.agent.nodes.send_replies import send_replies


def build_graph():
    builder = StateGraph(EmailState)

    builder.add_node("fetch_emails", fetch_emails)
    builder.add_node("classify_emails", classify_emails)
    builder.add_node("generate_report", generate_report)
    builder.add_node("draft_replies", draft_replies)
    builder.add_node("human_review", human_review)
    builder.add_node("send_replies", send_replies)

    builder.add_edge(START, "fetch_emails")
    builder.add_edge("fetch_emails", "classify_emails")
    builder.add_edge("classify_emails", "generate_report")
    builder.add_edge("generate_report", "draft_replies")
    builder.add_edge("draft_replies", "human_review")
    builder.add_edge("human_review", "send_replies")
    builder.add_edge("send_replies", END)

    checkpointer = MemorySaver()

    return builder.compile(
        checkpointer=checkpointer,
        interrupt_before=["human_review"],
    )


graph = build_graph()
