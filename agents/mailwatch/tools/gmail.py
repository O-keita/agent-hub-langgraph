import os
import base64
import email as email_lib
from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv
from bs4 import BeautifulSoup
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

load_dotenv()

SCOPES = ["https://www.googleapis.com/auth/gmail.modify"]

CREDENTIALS_PATH = os.getenv("GMAIL_CREDENTIALS_PATH", "credentials.json")
TOKEN_PATH = os.getenv("GMAIL_TOKEN_PATH", "token.json")


# ─────────────────────────────────────────────
# Auth
# ─────────────────────────────────────────────

def get_gmail_service():
    creds = None

    if os.path.exists(TOKEN_PATH):
        creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_PATH, SCOPES)
            creds = flow.run_local_server(port=0)

        with open(TOKEN_PATH, "w") as token_file:
            token_file.write(creds.to_json())

    return build("gmail", "v1", credentials=creds)


# ─────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────

def _extract_body(payload: dict) -> str:
    """Recursively extract plain text body from a Gmail message payload."""
    mime_type = payload.get("mimeType", "")

    if mime_type == "text/plain":
        data = payload.get("body", {}).get("data", "")
        return base64.urlsafe_b64decode(data + "==").decode("utf-8", errors="ignore")

    if mime_type == "text/html":
        data = payload.get("body", {}).get("data", "")
        html = base64.urlsafe_b64decode(data + "==").decode("utf-8", errors="ignore")
        return BeautifulSoup(html, "html.parser").get_text(separator=" ", strip=True)

    if "parts" in payload:
        for part in payload["parts"]:
            text = _extract_body(part)
            if text:
                return text

    return ""


def _get_header(headers: list[dict], name: str) -> str:
    """Extract a specific header value from the Gmail headers list."""
    for header in headers:
        if header["name"].lower() == name.lower():
            return header["value"]
    return ""


# ─────────────────────────────────────────────
# Public API
# ─────────────────────────────────────────────

def fetch_emails(lookback_hours: int = 12) -> list[dict]:
    service = get_gmail_service()

    after_timestamp = int(
        (datetime.now(timezone.utc) - timedelta(hours=lookback_hours)).timestamp()
    )
    query = f"is:unread after:{after_timestamp}"

    result = service.users().messages().list(userId="me", q=query).execute()
    messages = result.get("messages", [])

    emails = []
    for msg in messages:
        full_msg = (
            service.users()
            .messages()
            .get(userId="me", id=msg["id"], format="full")
            .execute()
        )

        headers = full_msg.get("payload", {}).get("headers", [])
        body = _extract_body(full_msg.get("payload", {}))

        emails.append({
            "id": full_msg["id"],
            "thread_id": full_msg["threadId"],
            "from_address": _get_header(headers, "From"),
            "subject": _get_header(headers, "Subject"),
            "date": _get_header(headers, "Date"),
            "body": body,
            "category": "",
            "category_reason": "",
        })

    return emails


def send_email(to: str, subject: str, body: str, thread_id: str) -> str:
    service = get_gmail_service()

    msg = email_lib.message.EmailMessage()
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(body)

    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    result = (
        service.users()
        .messages()
        .send(userId="me", body={"raw": raw, "threadId": thread_id})
        .execute()
    )

    return result["id"]


def mark_as_read(message_id: str) -> None:
    service = get_gmail_service()
    service.users().messages().modify(
        userId="me",
        id=message_id,
        body={"removeLabelIds": ["UNREAD"]},
    ).execute()
