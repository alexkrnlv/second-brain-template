"""WhatsApp checker - detects new messages by reading the bridge's SQLite DB.

Reads directly from the whatsapp-mcp bridge's store directory in read-only mode.
No API calls needed - purely local.

Configure the path to your WhatsApp bridge store directory below.
"""

from __future__ import annotations

import logging
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from event import Event, EventSource, EventPriority, TriageAction
from checkers import BaseChecker, register
from config import get_contact_priority

log = logging.getLogger("heartbeat.whatsapp")

# Configure the path to your WhatsApp bridge SQLite store.
# Default assumes whatsapp-mcp is cloned alongside the second-brain repo.
WA_STORE = Path.home() / "Code" / "whatsapp-mcp" / "whatsapp-bridge" / "store"


@register("whatsapp")
class WhatsAppChecker(BaseChecker):

    async def check(self) -> list[Event]:
        # Find the messages DB
        db_path = WA_STORE / "messages.db"
        if not db_path.exists():
            log.warning("WhatsApp messages DB not found: %s", db_path)
            return []

        last_ts = self.state.get("last_message_ts", "2000-01-01T00:00:00")
        events: list[Event] = []

        try:
            # Open in read-only mode to avoid WAL locking conflicts
            conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            # Get messages newer than last check, not from self
            cursor.execute("""
                SELECT m.id, m.chat_jid, c.name, m.sender, m.content, m.timestamp
                FROM messages m
                LEFT JOIN chats c ON m.chat_jid = c.jid
                WHERE m.is_from_me = 0
                  AND m.timestamp > ?
                  AND m.content IS NOT NULL
                  AND m.content != ''
                ORDER BY m.timestamp DESC
                LIMIT 50
            """, (last_ts,))

            rows = cursor.fetchall()
            conn.close()
        except sqlite3.OperationalError as e:
            log.error("WhatsApp DB error: %s", e)
            return []

        for row in rows:
            chat_name = row["name"] or ""
            sender = row["sender"] or ""
            content = (row["content"] or "")[:200]
            ts = row["timestamp"] or ""
            chat_jid = row["chat_jid"] or ""

            # Skip messages from unnamed contacts (unsaved numbers)
            if not chat_name or chat_name.startswith("+"):
                continue

            # Skip group messages for now (JIDs ending in @g.us)
            if "@g.us" in chat_jid:
                continue

            # Determine priority (configure contacts in PROACTIVE.md)
            contact_priority = get_contact_priority(self.config, chat_name)

            if contact_priority == "critical":
                priority = EventPriority.CRITICAL
                triage = TriageAction.ESCALATE
            elif contact_priority == "high":
                priority = EventPriority.HIGH
                triage = TriageAction.ESCALATE
            else:
                priority = EventPriority.MEDIUM
                triage = TriageAction.NOTIFY

            short_content = content if len(content) < 80 else content[:77] + "..."
            events.append(Event(
                source=EventSource.WHATSAPP,
                event_type="unread_message",
                priority=priority,
                summary=f"WhatsApp from {chat_name}: {short_content}",
                payload={
                    "chat_jid": chat_jid,
                    "sender": sender,
                    "text": content,
                    "timestamp": ts,
                },
                triage=triage,
                event_id=f"whatsapp:msg:{chat_jid}:{ts}",
                contact_name=chat_name,
            ))

        log.info("WhatsApp: %d new messages, %d events", len(rows), len(events))
        return events

    def update_state(self, events: list[Event]) -> dict[str, Any]:
        # Track the latest message timestamp
        latest = self.state.get("last_message_ts", "2000-01-01T00:00:00")
        for e in events:
            ts = e.payload.get("timestamp", "")
            if ts and ts > latest:
                latest = ts

        return {
            "last_message_ts": latest,
            "last_check": datetime.now(timezone.utc).isoformat(),
        }
