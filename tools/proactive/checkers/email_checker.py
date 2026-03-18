"""Email checker - detects new unread emails via MS365 Graph API.

Uses the MS365 bearer token (auto-refreshed every 15 min by launchd).
IMAP for personal accounts can be added later.
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

import httpx

from event import Event, EventSource, EventPriority, TriageAction
from checkers import BaseChecker, register
from config import get_contact_priority

log = logging.getLogger("heartbeat.email")

GRAPH_API = "https://graph.microsoft.com/v1.0"


@register("email")
class EmailChecker(BaseChecker):

    async def check(self) -> list[Event]:
        bearer = self.config.get("ms365_bearer", "")
        if not bearer:
            log.warning("No MS365 bearer token configured")
            return []

        events: list[Event] = []
        last_check = self.state.get("last_check")

        headers = {"Authorization": f"Bearer {bearer}"}

        try:
            async with httpx.AsyncClient(timeout=15) as client:
                # Fetch unread emails, newest first
                params: dict[str, str] = {
                    "$filter": "isRead eq false",
                    "$select": "id,subject,from,receivedDateTime,bodyPreview",
                    "$top": "15",
                    "$orderby": "receivedDateTime desc",
                }

                resp = await client.get(
                    f"{GRAPH_API}/me/mailFolders/inbox/messages",
                    params=params,
                    headers=headers,
                )

                if resp.status_code == 401:
                    log.warning("MS365 token expired (401)")
                    return []
                resp.raise_for_status()
                data = resp.json()
        except Exception as e:
            log.error("MS365 Mail API error: %s", e)
            return []

        # Ignore patterns from config
        ignore_keywords = ["unsubscribe", "newsletter", "promotional", "noreply"]
        channel_rules = self.config.get("rules", {}).get("channels", {}).get("email", {})
        ignore_str = " ".join(channel_rules.get("ignore", []))
        for word in ignore_str.lower().split(","):
            word = word.strip()
            if word:
                ignore_keywords.append(word)

        # Priority senders from config (configure in PROACTIVE.md)
        priority_senders: list[str] = []
        for s in channel_rules.get("priority_contacts", []):
            priority_senders.append(s.lower())

        for msg in data.get("value", []):
            msg_id = msg.get("id", "")
            subject = msg.get("subject", "(no subject)")
            body_preview = msg.get("bodyPreview", "")[:150]
            received = msg.get("receivedDateTime", "")

            # Extract sender
            from_data = msg.get("from", {}).get("emailAddress", {})
            sender_email = from_data.get("address", "").lower()
            sender_name = from_data.get("name", sender_email)

            # Skip ignored senders/subjects
            subject_lower = subject.lower()
            if any(kw in subject_lower for kw in ignore_keywords):
                continue
            if any(kw in sender_email for kw in ["noreply", "no-reply", "mailer-daemon"]):
                continue

            # Check if this email was already seen
            event_id = f"email:unread:{msg_id[:30]}"

            # Determine priority
            is_priority = any(
                ps in sender_email or ps in sender_name.lower()
                for ps in priority_senders
            )

            # Also check general contact priorities
            contact_priority = get_contact_priority(self.config, sender_name)

            if is_priority or contact_priority in ("critical", "high"):
                priority = EventPriority.HIGH
                triage = TriageAction.ESCALATE
            elif contact_priority == "medium":
                priority = EventPriority.MEDIUM
                triage = TriageAction.NOTIFY
            else:
                priority = EventPriority.LOW
                triage = TriageAction.NOTIFY

            events.append(Event(
                source=EventSource.EMAIL,
                event_type="unread_email",
                priority=priority,
                summary=f"Email from {sender_name}: {subject}",
                payload={
                    "msg_id": msg_id,
                    "subject": subject,
                    "sender_email": sender_email,
                    "sender_name": sender_name,
                    "body_preview": body_preview,
                    "received": received,
                },
                triage=triage,
                event_id=event_id,
                contact_name=sender_name,
            ))

        log.info("Email: %d unread, %d events", len(data.get("value", [])), len(events))
        return events

    def update_state(self, events: list[Event]) -> dict[str, Any]:
        return {
            "last_check": datetime.now(timezone.utc).isoformat(),
        }
