"""State management for the Proactive Layer.

All state lives in a single JSON file. Atomic writes prevent corruption.
"""

from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any

DEFAULT_STATE: dict[str, Any] = {
    "schema_version": "2.0.0",
    "last_heartbeat": None,
    "heartbeat_count": 0,
    "last_seen": {},
    "processed_events": [],      # list of event_id strings (pruned after 24h)
    "processed_timestamps": {},   # event_id -> ISO timestamp (for pruning)
    "pending_approvals": {},
    # v2 additions
    "trigger_cooldowns": {},     # trigger_key -> date_str (rate limiting)
    "last_analysis": None,       # ISO timestamp of last Claude analysis call
}


def load_state(path: Path) -> dict:
    """Load state from JSON file, returning default state if missing/corrupt.

    Backward-compatible: v1.0.0 state files get v2 fields added automatically.
    """
    if not path.exists():
        return dict(DEFAULT_STATE)
    try:
        data = json.loads(path.read_text())
        # Ensure all expected keys exist (handles v1 -> v2 migration)
        for key, default in DEFAULT_STATE.items():
            data.setdefault(key, default if not isinstance(default, (dict, list)) else type(default)())
        # Bump schema version on existing v1 state
        if data.get("schema_version") == "1.0.0":
            data["schema_version"] = "2.0.0"
        return data
    except (json.JSONDecodeError, OSError):
        return dict(DEFAULT_STATE)


def save_state(path: Path, state: dict) -> None:
    """Atomically write state to JSON file (write tmp + rename)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "w") as f:
            json.dump(state, f, indent=2)
        os.replace(tmp, path)
    except Exception:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def mark_processed(state: dict, event_id: str) -> None:
    """Mark an event_id as processed with current timestamp."""
    if event_id not in state["processed_events"]:
        state["processed_events"].append(event_id)
    state["processed_timestamps"][event_id] = datetime.now(timezone.utc).isoformat()


def is_processed(state: dict, event_id: str) -> bool:
    """Check if an event_id was already processed."""
    return event_id in state["processed_events"]


def prune_processed(state: dict, max_age_hours: int = 24) -> None:
    """Remove processed events older than max_age_hours."""
    cutoff = datetime.now(timezone.utc) - timedelta(hours=max_age_hours)
    timestamps = state.get("processed_timestamps", {})

    to_remove = []
    for eid, ts_str in timestamps.items():
        try:
            ts = datetime.fromisoformat(ts_str)
            if ts < cutoff:
                to_remove.append(eid)
        except (ValueError, TypeError):
            to_remove.append(eid)

    for eid in to_remove:
        state["processed_events"] = [e for e in state["processed_events"] if e != eid]
        timestamps.pop(eid, None)
