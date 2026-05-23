import os
from dotenv import load_dotenv
from agents.mailwatch.tools.gmail import fetch_emails as gmail_fetch
from agents.mailwatch.agent.state import EmailState

load_dotenv()


def fetch_emails(state: EmailState) -> dict:
    lookback_hours = int(os.getenv("EMAIL_LOOKBACK_HOURS", 12))
    emails = gmail_fetch(lookback_hours=lookback_hours)
    return {"emails": emails}
