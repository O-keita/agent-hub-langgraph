import operator
from typing import Annotated
from typing_extensions import TypedDict


class Email(TypedDict):
    id: str
    from_address: str
    subject: str
    body: str
    date: str
    category: str          # set by classify_emails: needs_reply | informational | automated | unclear
    category_reason: str   # set by classify_emails: one-sentence explanation of the classification


class Draft(TypedDict):
    email_id: str
    to: str
    subject: str
    draft_body: str
    status: str            # pending | accepted | edited | rejected


class EmailError(TypedDict):
    email_id: str
    node: str              # which node produced the error
    message: str


class EmailState(TypedDict):
    # Populated by fetch_emails
    emails: list[Email]

    # Populated by generate_report
    report: str

    # Populated by draft_replies, mutated by human_review
    drafts: list[Draft]

    # Accumulated across all nodes — appended, never replaced
    sent_ids: Annotated[list[str], operator.add]
    errors: Annotated[list[EmailError], operator.add]
