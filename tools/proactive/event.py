"""Event dataclass and enums for the Proactive Layer."""

from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional


class EventSource(Enum):
    SLACK = "slack"
    JIRA = "jira"
    EMAIL = "email"
    WHATSAPP = "whatsapp"
    TODOIST = "todoist"
    CALENDAR = "calendar"
    PROACTIVE = "proactive"  # Internal triggers (deadlines, silence, meeting prep)


class EventPriority(Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class TriageAction(Enum):
    NOTIFY = "notify"       # Plain Telegram notification
    ESCALATE = "escalate"   # Invoke Claude to draft a response
    SKIP = "skip"           # Log only, no notification


@dataclass
class Event:
    source: EventSource
    event_type: str                          # e.g. "unread_dm", "new_comment", "overdue_task"
    priority: EventPriority
    summary: str                             # Human-readable one-liner
    payload: dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    triage: TriageAction = TriageAction.NOTIFY
    event_id: str = ""                       # Dedup key: "{source}:{type}:{unique_id}"
    contact_name: Optional[str] = None
    channel: Optional[str] = None
    analysis: Optional[dict[str, Any]] = None  # Populated after Claude cycle analysis

    def to_dict(self) -> dict:
        d = asdict(self)
        d["source"] = self.source.value
        d["priority"] = self.priority.value
        d["triage"] = self.triage.value
        d["timestamp"] = self.timestamp.isoformat()
        if self.analysis:
            d["analysis"] = self.analysis
        return d

    def to_prompt_str(self) -> str:
        """Compact representation for the Claude analysis prompt."""
        parts = [
            f"[{self.source.value.upper()}] {self.event_type}",
            f"From: {self.contact_name or 'unknown'}",
            f"Summary: {self.summary}",
        ]
        # Include key payload fields for Claude to analyze
        key_fields = {k: v for k, v in self.payload.items()
                      if k in ("text", "comment_text", "body_preview", "content",
                               "subject", "issue_key", "issue_summary", "task_id",
                               "thread_ts", "channel_id", "channel_name",
                               "start_time", "end_time", "location", "attendees")}
        if key_fields:
            parts.append(f"Content: {json.dumps(key_fields, default=str)[:500]}")
        if self.channel:
            parts.append(f"Channel: {self.channel}")
        return " | ".join(parts)
