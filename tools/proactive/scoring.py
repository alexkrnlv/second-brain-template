"""Deterministic scoring engine for the Proactive Layer.

Scores events against FOCUS.json - the live priority state written by skills.
Zero Claude calls. Pure arithmetic. Runs in microseconds.
"""

from __future__ import annotations

import json
import logging
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from event import Event, EventSource

log = logging.getLogger("scoring")

SECOND_BRAIN_DIR = Path(__file__).resolve().parent.parent.parent
FOCUS_PATH = SECOND_BRAIN_DIR / ".sync-state" / "FOCUS.json"
FEEDBACK_PATH = SECOND_BRAIN_DIR / ".sync-state" / "feedback.jsonl"

# Thresholds (fresh FOCUS.json)
NOTIFY_THRESHOLD = 60
BATCH_THRESHOLD = 40
LOG_THRESHOLD = 20

# Stale thresholds (more permissive)
STALE_NOTIFY_THRESHOLD = 40

# Expired/missing: fallback mode
FALLBACK_SOURCES = {EventSource.CALENDAR, EventSource.TODOIST}
FALLBACK_CONTACT_LEVELS = {"critical"}


def load_focus(path: Path | None = None) -> dict[str, Any]:
    """Read FOCUS.json. Returns empty dict if missing or corrupt."""
    path = path or FOCUS_PATH
    if not path.exists():
        log.info("No FOCUS.json found - fallback mode")
        return {}
    try:
        data = json.loads(path.read_text())
        return data
    except (json.JSONDecodeError, OSError) as e:
        log.warning("Failed to read FOCUS.json: %s", e)
        return {}


def compute_staleness(focus: dict) -> float:
    """0.0 = fresh, 1.0 = fully expired. Linear decay over 24h past expires_at."""
    if not focus:
        return 1.0

    expires_str = focus.get("expires_at")
    if not expires_str:
        return 1.0

    try:
        expires_at = datetime.fromisoformat(expires_str)
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
    except (ValueError, TypeError):
        return 1.0

    now = datetime.now(timezone.utc)
    if now <= expires_at:
        return 0.0

    hours_past = (now - expires_at).total_seconds() / 3600
    return min(hours_past / 24.0, 1.0)


def load_feedback(path: Path | None = None) -> list[dict]:
    """Read feedback.jsonl (append-only mute log). Returns list of active mutes."""
    path = path or FEEDBACK_PATH
    if not path.exists():
        return []

    now = datetime.now(timezone.utc)
    active: list[dict] = []

    try:
        for line in path.read_text().splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                entry = json.loads(line)
                # Check if mute is still active
                ts = datetime.fromisoformat(entry.get("ts", ""))
                if ts.tzinfo is None:
                    ts = ts.replace(tzinfo=timezone.utc)
                duration_str = entry.get("duration", "24h")
                hours = int(duration_str.replace("h", ""))
                if now < ts + timedelta(hours=hours):
                    active.append(entry)
            except (json.JSONDecodeError, ValueError, TypeError):
                continue
    except OSError:
        pass

    return active


def is_suppressed(event: Event, focus: dict) -> bool:
    """Check if event matches any suppress pattern in FOCUS.json."""
    suppress_list = focus.get("suppress", [])
    if not suppress_list:
        return False

    now = datetime.now(timezone.utc)
    contact = (event.contact_name or "").lower()
    event_text = f"{event.summary} {event.event_type}".lower()

    for entry in suppress_list:
        # Check expiry
        until_str = entry.get("until")
        if until_str:
            try:
                until = datetime.fromisoformat(until_str)
                if until.tzinfo is None:
                    until = until.replace(tzinfo=timezone.utc)
                if now > until:
                    continue
            except (ValueError, TypeError):
                continue

        pattern = entry.get("pattern", "").lower()
        if not pattern:
            continue

        # Match against contact name or event text
        if pattern in contact or pattern in event_text:
            log.debug("Suppressed: %s (pattern: %s)", event.event_id, pattern)
            return True

    return False


def is_muted(event: Event, feedback: list[dict]) -> bool:
    """Check if event's contact is muted via feedback.jsonl."""
    if not feedback:
        return False

    contact = (event.contact_name or "").lower()
    if not contact:
        return False

    for entry in feedback:
        if entry.get("action") != "mute":
            continue
        target = entry.get("target", "").lower()
        if target and target in contact:
            log.debug("Muted: %s (target: %s)", event.event_id, target)
            return True

    return False


def score_event(event: Event, focus: dict, staleness: float,
                contact_priorities: dict | None = None) -> int:
    """Score an event against FOCUS.json. Returns 0-100.

    contact_priorities: from PROACTIVE.md config (name.lower() -> level string).
    Used as fallback when person is not in FOCUS.json.
    """
    # Fallback mode: only universal sources pass
    if staleness >= 1.0:
        return _fallback_score(event, contact_priorities or {})

    score = 0
    contact = (event.contact_name or "").lower()
    event_text = f"{event.summary} {event.payload.get('text', '')} {event.payload.get('body_preview', '')} {event.payload.get('subject', '')}".lower()

    # --- Person match (0-40 pts) ---
    person_scored = False

    # Check waiting_on (highest value - they replied to something we need)
    for wait in focus.get("waiting_on", []):
        wait_person = wait.get("person", "").lower()
        if wait_person and _name_match(contact, wait_person):
            # Check if topic also matches
            wait_kws = [kw.lower() for kw in wait.get("keywords", [])]
            if wait_kws and any(kw in event_text for kw in wait_kws):
                score += 40  # Exact match: person + topic
            else:
                score += 25  # Person we're waiting on, different topic
            person_scored = True
            break

    # Check hot_people
    if not person_scored:
        for hp in focus.get("hot_people", []):
            hp_slug = hp.get("slug", "").lower()
            if hp_slug and _name_match(contact, hp_slug):
                score += 35
                person_scored = True
                break

    # Fallback to PROACTIVE.md static tiers
    if not person_scored and contact_priorities:
        level = _lookup_contact_priority(contact, contact_priorities)
        if level == "critical":
            score += 35
        elif level == "high":
            score += 25
        elif level == "medium":
            score += 10
        # low = +0

    # --- Topic match (0-20 pts) ---
    best_topic_score = 0
    for item in focus.get("focus_items", []):
        item_kws = [kw.lower() for kw in item.get("keywords", [])]
        if item_kws and any(kw in event_text for kw in item_kws):
            prio = item.get("priority", "medium")
            if prio == "critical":
                pts = 20
            elif prio == "high":
                pts = 15
            else:
                pts = 10
            best_topic_score = max(best_topic_score, pts)

    # Also check hot_people keywords for topic relevance
    for hp in focus.get("hot_people", []):
        hp_kws = [kw.lower() for kw in hp.get("keywords", [])]
        if hp_kws and any(kw in event_text for kw in hp_kws):
            best_topic_score = max(best_topic_score, 10)

    score += best_topic_score

    # --- Source urgency (0-15 pts) ---
    if event.source == EventSource.CALENDAR:
        # Calendar events always notify - already filtered to 15-min window by checker
        return max(score + 15, 70)
    elif event.source == EventSource.TODOIST:
        if "overdue" in event.event_type:
            # Todoist overdue always notifies (Todoist = ground truth)
            return max(score + 10, 65)
        else:
            score += 5  # Due soon
    elif event.event_type in ("unread_dm", "direct_message", "unread_message"):
        score += 5
    elif event.event_type in ("mention", "channel_mention"):
        score += 5

    return min(score, 100)


def _fallback_score(event: Event, contact_priorities: dict) -> int:
    """Minimal scoring when FOCUS.json is expired/missing.

    Only CRITICAL contacts, Todoist overdue, and Calendar events pass.
    """
    # Calendar and Todoist always pass in fallback
    if event.source == EventSource.CALENDAR:
        return 70
    if event.source == EventSource.TODOIST and "overdue" in event.event_type:
        return 65

    # CRITICAL contacts pass
    contact = (event.contact_name or "").lower()
    level = _lookup_contact_priority(contact, contact_priorities)
    if level == "critical":
        return 65

    # Everything else gets logged
    return 15


def notify_threshold(staleness: float) -> int:
    """Dynamic NOTIFY threshold based on staleness."""
    if staleness <= 0.5:
        return NOTIFY_THRESHOLD  # 60
    elif staleness < 1.0:
        # Linear interpolation from 60 to 40 as staleness goes 0.5 -> 1.0
        return int(NOTIFY_THRESHOLD - (staleness - 0.5) * 2 * (NOTIFY_THRESHOLD - STALE_NOTIFY_THRESHOLD))
    else:
        return STALE_NOTIFY_THRESHOLD  # 40


def batch_threshold(staleness: float) -> int:
    """Dynamic BATCH threshold based on staleness."""
    if staleness <= 0.5:
        return BATCH_THRESHOLD  # 40
    else:
        return 30  # More permissive when stale


def _name_match(contact_name: str, slug_or_name: str) -> bool:
    """Fuzzy match: 'John Smith' matches 'john-smith' and vice versa."""
    if not contact_name or not slug_or_name:
        return False

    # Normalize both to lowercase, replace hyphens with spaces
    a = contact_name.lower().replace("-", " ").strip()
    b = slug_or_name.lower().replace("-", " ").strip()

    # Exact match
    if a == b:
        return True

    # One contains the other (handles partial names)
    if a in b or b in a:
        return True

    # Check if all words in the shorter string appear in the longer
    a_words = set(a.split())
    b_words = set(b.split())
    if len(a_words) >= 2 and len(b_words) >= 2:
        return a_words == b_words

    return False


def _lookup_contact_priority(contact: str, priorities: dict) -> str:
    """Look up contact in PROACTIVE.md priority dict. Handles name variations."""
    if not contact:
        return "low"

    # Direct lookup
    if contact in priorities:
        return priorities[contact]

    # Try matching with different separators
    normalized = contact.replace("-", " ").strip()
    for name, level in priorities.items():
        if name.replace("-", " ").strip() == normalized:
            return level

    return "low"
