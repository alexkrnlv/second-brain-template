"""Proactive trigger generator for the heartbeat layer v2.

Generates synthetic events from internal state - deadlines, silence detection,
calendar enrichment, commitment reminders. These are NOT from channel polling.
"""

from __future__ import annotations

import json
import logging
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from event import Event, EventSource, EventPriority, TriageAction

log = logging.getLogger("heartbeat.triggers")

# Auto-detect the second-brain repo root (two levels up from this file)
SECOND_BRAIN_DIR = Path(__file__).resolve().parent.parent.parent
PERSON_TRACKING = SECOND_BRAIN_DIR / ".sync-state" / "person-tracking.json"
URGENT_MD = SECOND_BRAIN_DIR / "hot" / "URGENT.md"

# Rate limits: max triggers per type per cycle
MAX_DEADLINE_TRIGGERS = 5
MAX_SILENCE_TRIGGERS = 3
MAX_COMMITMENT_TRIGGERS = 3


def generate_triggers(config: dict[str, Any], state: dict[str, Any]) -> list[Event]:
    """Generate proactive triggers from internal state.

    Returns synthetic Event objects with source=PROACTIVE.
    Respects rate limiting via state['trigger_cooldowns'].
    """
    triggers: list[Event] = []
    cooldowns = state.get("trigger_cooldowns", {})
    today = date.today()
    today_str = today.isoformat()

    # 1. Deadline triggers - person-tracking next_action_deadline
    deadline_triggers = _deadline_triggers(today_str, cooldowns)
    triggers.extend(deadline_triggers[:MAX_DEADLINE_TRIGGERS])

    # 2. Silence triggers - expected response missing too long
    silence_triggers = _silence_triggers(today, cooldowns)
    triggers.extend(silence_triggers[:MAX_SILENCE_TRIGGERS])

    # 3. Commitment triggers - URGENT.md items for today
    commitment_triggers = _commitment_triggers(today_str, cooldowns)
    triggers.extend(commitment_triggers[:MAX_COMMITMENT_TRIGGERS])

    # 4. Follow-up triggers - unanswered approval requests from yesterday
    followup_triggers = _followup_triggers(state, today_str)
    triggers.extend(followup_triggers)

    log.info("Generated %d proactive triggers", len(triggers))
    return triggers


def _deadline_triggers(today_str: str, cooldowns: dict) -> list[Event]:
    """People with next_action_deadline today or overdue."""
    tracking = _load_person_tracking()
    triggers: list[Event] = []

    for slug, entry in tracking.items():
        deadline = entry.get("next_action_deadline")
        action = entry.get("next_action")
        if not deadline or not action:
            continue

        if deadline > today_str:
            continue  # Not yet due

        name = entry.get("name", slug)
        event_id = f"proactive:deadline:{slug}:{deadline}"

        # Rate limit: one alert per person per day
        cooldown_key = f"deadline:{slug}"
        if _is_cooled_down(cooldowns, cooldown_key, today_str):
            continue

        overdue_days = (date.fromisoformat(today_str) - date.fromisoformat(deadline)).days
        if overdue_days > 0:
            summary = f"OVERDUE ({overdue_days}d): {action} - {name}"
            priority = EventPriority.HIGH
        else:
            summary = f"Due today: {action} - {name}"
            priority = EventPriority.MEDIUM

        triggers.append(Event(
            source=EventSource.PROACTIVE,
            event_type="deadline_reminder",
            priority=priority,
            summary=summary,
            payload={
                "person_slug": slug,
                "person_name": name,
                "action": action,
                "deadline": deadline,
                "overdue_days": overdue_days,
                "context": entry.get("context_summary", ""),
            },
            triage=TriageAction.NOTIFY,
            event_id=event_id,
            contact_name=name,
        ))

        _set_cooldown(cooldowns, cooldown_key, today_str)

    return triggers


def _silence_triggers(today: date, cooldowns: dict) -> list[Event]:
    """People with expected interactions that are overdue."""
    tracking = _load_person_tracking()
    triggers: list[Event] = []
    today_str = today.isoformat()

    # Frequency -> max days between contacts
    freq_thresholds = {
        "daily": 2,
        "weekly": 10,
        "biweekly": 21,
        "monthly": 45,
    }

    for slug, entry in tracking.items():
        last_contact = entry.get("last_contact")
        freq = entry.get("interaction_frequency", "")
        if not last_contact or freq not in freq_thresholds:
            continue

        threshold = freq_thresholds[freq]
        last_date = date.fromisoformat(last_contact)
        days_since = (today - last_date).days

        if days_since <= threshold:
            continue

        name = entry.get("name", slug)
        event_id = f"proactive:silence:{slug}:{today_str}"

        cooldown_key = f"silence:{slug}"
        if _is_cooled_down(cooldowns, cooldown_key, today_str):
            continue

        pending = entry.get("next_action", "")
        summary = f"No contact with {name} in {days_since} days (expected: {freq})"
        if pending:
            summary += f". Pending: {pending}"

        triggers.append(Event(
            source=EventSource.PROACTIVE,
            event_type="silence_alert",
            priority=EventPriority.LOW,
            summary=summary,
            payload={
                "person_slug": slug,
                "person_name": name,
                "days_since_contact": days_since,
                "expected_frequency": freq,
                "threshold_days": threshold,
                "pending_action": pending,
                "context": entry.get("context_summary", ""),
            },
            triage=TriageAction.NOTIFY,
            event_id=event_id,
            contact_name=name,
        ))

        _set_cooldown(cooldowns, cooldown_key, today_str)

    return triggers


def _commitment_triggers(today_str: str, cooldowns: dict) -> list[Event]:
    """Items from URGENT.md with today's date mentioned as deadline."""
    try:
        if not URGENT_MD.exists():
            return []

        content = URGENT_MD.read_text()
        triggers: list[Event] = []

        # Look for lines mentioning today's date or "today"
        # Format the date in common patterns
        today_date = date.fromisoformat(today_str)
        date_patterns = [
            today_str,  # 2026-03-03
            today_date.strftime("%b %d"),  # Mar 03
            today_date.strftime("%b %-d"),  # Mar 3
            "today",
        ]

        for i, line in enumerate(content.splitlines()):
            line_lower = line.lower().strip()
            if not line_lower or line_lower.startswith("#"):
                continue

            # Check if any date pattern appears in the line
            matched = any(p.lower() in line_lower for p in date_patterns)
            if not matched:
                continue

            # Skip the header/week-of line
            if "week of" in line_lower or "updated:" in line_lower:
                continue

            event_id = f"proactive:commitment:{today_str}:{i}"

            cooldown_key = f"commitment:{i}"
            if _is_cooled_down(cooldowns, cooldown_key, today_str):
                continue

            clean_line = line.strip().lstrip("- *")[:200]

            triggers.append(Event(
                source=EventSource.PROACTIVE,
                event_type="commitment_reminder",
                priority=EventPriority.MEDIUM,
                summary=f"Commitment: {clean_line}",
                payload={"source_file": "hot/URGENT.md", "line": clean_line},
                triage=TriageAction.NOTIFY,
                event_id=event_id,
            ))

            _set_cooldown(cooldowns, cooldown_key, today_str)

        return triggers

    except Exception as e:
        log.error("Commitment trigger scan failed: %s", e)
        return []


def _followup_triggers(state: dict, today_str: str) -> list[Event]:
    """Check for unanswered approval requests older than 4 hours."""
    pending = state.get("pending_approvals", {})
    triggers: list[Event] = []
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(hours=4)

    for approval_id, approval in pending.items():
        if approval.get("status") != "pending":
            continue

        created_str = approval.get("created_at", "")
        try:
            created = datetime.fromisoformat(created_str)
        except (ValueError, TypeError):
            continue

        if created >= cutoff:
            continue  # Not old enough

        event_id = f"proactive:followup:{approval_id}"
        draft_preview = approval.get("draft_text", "")[:100]

        triggers.append(Event(
            source=EventSource.PROACTIVE,
            event_type="followup_reminder",
            priority=EventPriority.LOW,
            summary=f"Unanswered approval: {draft_preview}",
            payload={
                "approval_id": approval_id,
                "original_event_id": approval.get("event_id", ""),
                "action_type": approval.get("action_type", ""),
                "hours_pending": round((now - created).total_seconds() / 3600, 1),
            },
            triage=TriageAction.NOTIFY,
            event_id=event_id,
        ))

    return triggers


def _load_person_tracking() -> dict[str, Any]:
    """Load person-tracking.json."""
    try:
        data = json.loads(PERSON_TRACKING.read_text())
        return data.get("people", {})
    except (json.JSONDecodeError, OSError, FileNotFoundError):
        return {}


def _is_cooled_down(cooldowns: dict, key: str, today_str: str) -> bool:
    """Check if a trigger type is still in cooldown (one per day)."""
    return cooldowns.get(key) == today_str


def _set_cooldown(cooldowns: dict, key: str, today_str: str) -> None:
    """Mark a trigger type as fired for today."""
    cooldowns[key] = today_str
