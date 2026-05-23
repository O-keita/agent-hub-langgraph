from agents.mailwatch.agent.state import EmailState


def human_review(state: EmailState) -> dict:
    """
    This node runs after the human interrupt is resumed.
    By the time this node executes, the human has already injected
    their decisions into state via graph.update_state(). This node
    validates that every draft has a final status and rejects any
    that are still pending.
    """
    updated_drafts = []

    for draft in state["drafts"]:
        if draft["status"] == "pending":
            updated_drafts.append({**draft, "status": "rejected"})
        else:
            updated_drafts.append(draft)

    return {"drafts": updated_drafts}
