#!/usr/bin/env python3
"""Proactive Layer Heartbeat v3 - FOCUS.json Scoring.

Runs every 5 minutes via LaunchAgent. Checks all channels for new events,
scores them deterministically against FOCUS.json (written by skills),
and routes to NOTIFY / BATCH / LOG / SKIP.

v3 flow: checkers -> events -> score against FOCUS.json -> route by score
No Claude calls. Zero cost per cycle.
"""

from __future__ import annotations

import argparse
import asyncio
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path

# Ensure the proactive package is importable
sys.path.insert(0, str(Path(__file__).parent))

# Optional: Memory fragment store (if you have a memory-server module)
_MEMORY_SERVER_DIR = str(Path(__file__).resolve().parent.parent / "memory-server")
if _MEMORY_SERVER_DIR not in sys.path:
    sys.path.insert(0, _MEMORY_SERVER_DIR)

from config import load_config, is_active_hours
from state import load_state, save_state, mark_processed, is_processed, prune_processed
from event import Event, EventPriority
from notify import send_notification
from scoring import (
    load_focus, load_feedback, compute_staleness,
    score_event, is_suppressed, is_muted,
    notify_threshold, batch_threshold, LOG_THRESHOLD,
)

# Import checkers to trigger registration
from checkers import CHECKER_REGISTRY
from checkers.todoist_checker import TodoistChecker  # noqa: F401
from checkers.calendar_checker import CalendarChecker  # noqa: F401
from checkers.slack_checker import SlackChecker  # noqa: F401
from checkers.jira_checker import JiraChecker  # noqa: F401
from checkers.email_checker import EmailChecker  # noqa: F401
from checkers.whatsapp_checker import WhatsAppChecker  # noqa: F401

PROACTIVE_DIR = Path(__file__).parent
SECOND_BRAIN_DIR = PROACTIVE_DIR.parent.parent
STATE_FILE = PROACTIVE_DIR / "state.json"
CONFIG_FILE = SECOND_BRAIN_DIR / "PROACTIVE.md"
LOG_FILE = PROACTIVE_DIR / "heartbeat.log"
MEMORY_DB_PATH = PROACTIVE_DIR.parent / "memory-server" / "memory.db"

# Max log size before truncation (10 MB)
MAX_LOG_BYTES = 10 * 1024 * 1024

# Priority sort order (used for display, scoring handles actual decisions)
PRIORITY_ORDER = {
    EventPriority.CRITICAL: 0,
    EventPriority.HIGH: 1,
    EventPriority.MEDIUM: 2,
    EventPriority.LOW: 3,
}

logging.basicConfig(
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    level=logging.INFO,
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
    ],
)
log = logging.getLogger("heartbeat")


async def safe_check(name: str, checker) -> list[Event]:
    """Run a single checker with timeout and error isolation."""
    try:
        return await asyncio.wait_for(checker.check(), timeout=30)
    except asyncio.TimeoutError:
        log.error("Checker %s timed out (30s)", name)
        return []
    except Exception as e:
        log.error("Checker %s error: %s", name, e, exc_info=True)
        return []


def _capture_event_fragment(event: Event, outcome: str) -> None:
    """Store an event as a memory fragment for interaction history.

    Requires a memory-server module with a db.py that exposes get_db() and remember().
    If the memory-server is not set up, this silently does nothing.
    """
    try:
        import db as memory_db
        conn = memory_db.get_db(str(MEMORY_DB_PATH))

        contact = event.contact_name or "unknown"
        source = event.source.value
        content = f"{outcome}: {event.summary} (from {contact} via {source})"
        if len(content) > 300:
            content = content[:297] + "..."

        topic_map = {
            "slack": "slack",
            "jira": "jira",
            "email": "email",
            "whatsapp": "whatsapp",
            "todoist": "todoist",
            "calendar": "calendar",
            "proactive": "second-brain",
        }
        topic = topic_map.get(source, "second-brain")

        imp_map = {
            "notified": 0.5,
            "batched": 0.4,
            "silent": 0.2,
            "suppressed": 0.1,
        }
        importance = imp_map.get(outcome, 0.3)

        keywords = [w for w in [contact, source, event.event_type] if w]

        memory_db.remember(
            conn,
            content=content,
            type="fact",
            topic=topic,
            keywords=keywords,
            importance=importance,
            source=f"proactive:{outcome}",
        )
        conn.close()
    except Exception as e:
        log.debug("Fragment capture failed (non-critical): %s", e)


async def run_heartbeat(dry_run: bool = False) -> None:
    """Main heartbeat cycle (v3 - FOCUS.json scoring).

    1. Load FOCUS.json + feedback
    2. Run all checkers
    3. Score each event against FOCUS.json
    4. Route: NOTIFY / BATCH / LOG / SKIP
    5. Update state
    """
    # Rotate log if too large
    if LOG_FILE.exists() and LOG_FILE.stat().st_size > MAX_LOG_BYTES:
        LOG_FILE.write_text("")
        log.info("Log rotated (exceeded %d bytes)", MAX_LOG_BYTES)

    config = load_config(CONFIG_FILE)
    state = load_state(STATE_FILE)

    # Check active hours
    if not is_active_hours(config):
        log.debug("Outside active hours, skipping")
        save_state(STATE_FILE, state)
        return

    if not CHECKER_REGISTRY:
        log.warning("No checkers registered")
        return

    # --- Step 1: Load FOCUS.json + feedback ---
    focus = load_focus()
    feedback = load_feedback()
    staleness = compute_staleness(focus)
    contact_priorities = config.get("rules", {}).get("contact_priorities", {})

    if staleness >= 1.0:
        log.info("FOCUS.json expired/missing - fallback mode")
    elif staleness > 0:
        log.info("FOCUS.json staleness: %.1f", staleness)

    # --- Step 2: Run all checkers in parallel ---
    tasks: list[tuple[str, object, asyncio.Task]] = []
    for name, checker_cls in CHECKER_REGISTRY.items():
        checker = checker_cls(config, state.get("last_seen", {}).get(name, {}))
        task = asyncio.create_task(safe_check(name, checker))
        tasks.append((name, checker, task))

    all_events: list[Event] = []
    for name, checker, task in tasks:
        events = await task
        new_events = [e for e in events if not is_processed(state, e.event_id)]
        all_events.extend(new_events)
        state.setdefault("last_seen", {})[name] = checker.update_state(events)

    # Sort by checker-assigned priority (secondary to FOCUS score)
    all_events.sort(key=lambda e: PRIORITY_ORDER.get(e.priority, 99))

    # Nothing new? Done.
    if not all_events:
        state["last_heartbeat"] = datetime.now(timezone.utc).isoformat()
        state["heartbeat_count"] = state.get("heartbeat_count", 0) + 1
        prune_processed(state)
        save_state(STATE_FILE, state)
        log.info("Heartbeat #%d: no new events", state["heartbeat_count"])
        return

    log.info("Cycle: %d events", len(all_events))

    # --- Step 3: Score each event ---
    n_thresh = notify_threshold(staleness)
    b_thresh = batch_threshold(staleness)

    notify_queue: list[tuple[Event, int]] = []
    batch_queue: list[tuple[Event, int]] = []
    log_count = 0
    skip_count = 0
    suppress_count = 0

    for event in all_events:
        # Check suppress / mute first
        if is_suppressed(event, focus):
            _capture_event_fragment(event, "suppressed")
            mark_processed(state, event.event_id)
            suppress_count += 1
            continue

        if is_muted(event, feedback):
            _capture_event_fragment(event, "suppressed")
            mark_processed(state, event.event_id)
            suppress_count += 1
            continue

        score = score_event(event, focus, staleness, contact_priorities)

        if dry_run:
            label = "NOTIFY" if score >= n_thresh else "BATCH" if score >= b_thresh else "LOG" if score >= LOG_THRESHOLD else "SKIP"
            log.info("  [DRY %s score=%d] %s", label, score, event.to_prompt_str())
            continue

        if score >= n_thresh:
            notify_queue.append((event, score))
        elif score >= b_thresh:
            batch_queue.append((event, score))
        elif score >= LOG_THRESHOLD:
            _capture_event_fragment(event, "silent")
            log_count += 1
        else:
            skip_count += 1

        mark_processed(state, event.event_id)

    if dry_run:
        log.info("DRY RUN complete - %d events scored (thresholds: notify=%d, batch=%d)",
                 len(all_events), n_thresh, b_thresh)
        return

    # --- Step 4: Send notifications ---
    notified = 0
    for event, score in notify_queue:
        log.info("  NOTIFY (score=%d): %s", score, event.summary[:80])
        await send_notification(config, event)
        _capture_event_fragment(event, "notified")
        notified += 1

    # Batch: send as a single summary if we have items
    batched = 0
    if batch_queue:
        # Send individual plain notifications for batch items (simple for now)
        for event, score in batch_queue:
            log.info("  BATCH (score=%d): %s", score, event.summary[:80])
            await send_notification(config, event)
            _capture_event_fragment(event, "batched")
            batched += 1

    # --- Step 5: Update state ---
    state["last_heartbeat"] = datetime.now(timezone.utc).isoformat()
    state["heartbeat_count"] = state.get("heartbeat_count", 0) + 1
    prune_processed(state)
    save_state(STATE_FILE, state)

    log.info(
        "Heartbeat #%d: %d events - %d notified, %d batched, %d logged, %d skipped, %d suppressed",
        state["heartbeat_count"], len(all_events),
        notified, batched, log_count, skip_count, suppress_count,
    )


def main():
    parser = argparse.ArgumentParser(description="Proactive Layer Heartbeat v3")
    parser.add_argument("--dry-run", action="store_true",
                        help="Score events but don't send notifications or update state")
    args = parser.parse_args()

    try:
        asyncio.run(run_heartbeat(dry_run=args.dry_run))
    except KeyboardInterrupt:
        pass
    except Exception as e:
        log.error("Heartbeat failed: %s", e, exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
