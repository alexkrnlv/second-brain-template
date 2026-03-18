"""Context bundle builder for proactive layer v2.

Assembles project, people, and pattern context for the Claude analysis prompt.
Token budget: ~7K tokens (~28K chars). Loads in priority order, truncating
lower-priority sections if budget is exceeded.
"""

from __future__ import annotations

import json
import logging
import sys
from pathlib import Path
from typing import Any

from event import Event

# Optional: Memory fragment store
_MEMORY_SERVER_DIR = str(Path(__file__).resolve().parent.parent / "memory-server")
if _MEMORY_SERVER_DIR not in sys.path:
    sys.path.insert(0, _MEMORY_SERVER_DIR)

log = logging.getLogger("heartbeat.context")

# Auto-detect the second-brain repo root (two levels up from this file)
SECOND_BRAIN_DIR = Path(__file__).resolve().parent.parent.parent
PERSON_TRACKING = SECOND_BRAIN_DIR / ".sync-state" / "person-tracking.json"
ACTIVE_PROJECTS = SECOND_BRAIN_DIR / "hot" / "ACTIVE-PROJECTS.md"
URGENT_MD = SECOND_BRAIN_DIR / "hot" / "URGENT.md"
PEOPLE_DIR = SECOND_BRAIN_DIR / "warm" / "people"
MEMORY_DB_PATH = Path(__file__).parent.parent / "memory-server" / "memory.db"

# Budget in characters (~4 chars per token)
MAX_CONTEXT_CHARS = 28_000


def build_context(events: list[Event], triggers: list[Event], config: dict[str, Any]) -> str:
    """Build a context bundle for Claude cycle analysis.

    Loads sections in priority order, stopping when budget is exceeded.
    Returns a formatted string ready for the analysis prompt.
    """
    sections: list[str] = []
    remaining = MAX_CONTEXT_CHARS

    # 1. Person context for contacts in current events
    contact_names = _extract_contact_names(events + triggers)
    if contact_names:
        person_section = _build_person_context(contact_names)
        if person_section:
            sections.append(person_section)
            remaining -= len(person_section)

    # 2. Active projects (fits entirely at ~2K chars)
    if remaining > 2000:
        projects = _load_file(ACTIVE_PROJECTS, max_chars=min(3000, remaining))
        if projects:
            block = f"ACTIVE PROJECTS:\n{projects}"
            sections.append(block)
            remaining -= len(block)

    # 3. Urgent items (fits entirely at ~1.8K chars)
    if remaining > 1500:
        urgent = _load_file(URGENT_MD, max_chars=min(2500, remaining))
        if urgent:
            block = f"URGENT THIS WEEK:\n{urgent}"
            sections.append(block)
            remaining -= len(block)

    # 4. Needs-attention people (even if not in current events)
    if remaining > 1000:
        attention = _build_needs_attention(contact_names)
        if attention:
            sections.append(attention)
            remaining -= len(attention)

    # 5. Memory fragments for contact names + event topics
    if remaining > 500:
        memory = _recall_memory_fragments(events + triggers, max_chars=min(2000, remaining))
        if memory:
            sections.append(memory)
            remaining -= len(memory)

    return "\n\n".join(sections)


def _extract_contact_names(events: list[Event]) -> list[str]:
    """Get unique contact names from events."""
    names: list[str] = []
    seen: set[str] = set()
    for e in events:
        if e.contact_name and e.contact_name.lower() not in seen:
            names.append(e.contact_name)
            seen.add(e.contact_name.lower())
    return names


def _build_person_context(names: list[str]) -> str:
    """Build context section for named contacts."""
    tracking = _load_person_tracking()
    parts: list[str] = []

    for name in names[:8]:  # Cap at 8 contacts per cycle
        slug = name.lower().replace(" ", "-")

        # Person tracking entry
        entry = tracking.get(slug, {})
        if entry:
            lines = [f"  Role: {entry.get('relationship_type', 'unknown')}"]
            if entry.get("context_summary"):
                lines.append(f"  Context: {entry['context_summary']}")
            if entry.get("next_action"):
                lines.append(f"  Pending: {entry['next_action']}")
                if entry.get("next_action_deadline"):
                    lines.append(f"  Deadline: {entry['next_action_deadline']}")
            if entry.get("last_contact"):
                lines.append(f"  Last contact: {entry['last_contact']} ({entry.get('last_contact_type', 'unknown')})")
            parts.append(f"[{name}]\n" + "\n".join(lines))
        else:
            # Try person file directly
            person_file = PEOPLE_DIR / f"{slug}.md"
            if person_file.exists():
                try:
                    content = person_file.read_text()[:400]
                    parts.append(f"[{name}]\n  {content}")
                except OSError:
                    pass

    if not parts:
        return ""
    return "PEOPLE IN THIS CYCLE:\n" + "\n\n".join(parts)


def _load_person_tracking() -> dict[str, Any]:
    """Load person-tracking.json, cached per build_context call."""
    try:
        data = json.loads(PERSON_TRACKING.read_text())
        return data.get("people", {})
    except (json.JSONDecodeError, OSError, FileNotFoundError):
        return {}


def _build_needs_attention(already_mentioned: list[str]) -> str:
    """Find people with needs_attention=True or overdue deadlines not already in events."""
    from datetime import date

    tracking = _load_person_tracking()
    today = date.today().isoformat()
    mentioned_lower = {n.lower() for n in already_mentioned}
    attention: list[str] = []

    for slug, entry in tracking.items():
        name = entry.get("name", slug)
        if name.lower() in mentioned_lower:
            continue

        needs = entry.get("needs_attention", False)
        deadline = entry.get("next_action_deadline")
        overdue = deadline and deadline <= today and entry.get("next_action")

        if needs or overdue:
            line = f"- {name}"
            if entry.get("next_action"):
                line += f": {entry['next_action']}"
            if deadline:
                line += f" (deadline: {deadline})"
            attention.append(line)

    if not attention:
        return ""
    return "NEEDS ATTENTION (not in current events):\n" + "\n".join(attention[:10])


def _recall_memory_fragments(events: list[Event], max_chars: int = 2000) -> str:
    """Recall relevant memory fragments for events.

    Requires a memory-server module. Silently returns empty string if not available.
    """
    try:
        import db as memory_db
        conn = memory_db.get_db(str(MEMORY_DB_PATH))

        fragments: list[dict] = []
        seen_ids: set[int] = set()

        # Recall by contact names
        for e in events:
            if e.contact_name:
                results = memory_db.recall(conn, query=e.contact_name, limit=3)
                for f in results:
                    if f["id"] not in seen_ids:
                        fragments.append(f)
                        seen_ids.add(f["id"])

        # Recall by event summaries (top 3 events only)
        for e in events[:3]:
            keywords = " ".join(e.summary.split()[:5])
            if keywords:
                results = memory_db.recall(conn, query=keywords, limit=3)
                for f in results:
                    if f["id"] not in seen_ids:
                        fragments.append(f)
                        seen_ids.add(f["id"])

        conn.close()

        if not fragments:
            return ""

        lines = [f"- [{f['type']}] {f['content'][:200]}" for f in fragments[:10]]
        section = "MEMORY FRAGMENTS:\n" + "\n".join(lines)
        return section[:max_chars]

    except Exception as e:
        log.debug("Memory recall failed (non-critical): %s", e)
        return ""


def _load_file(path: Path, max_chars: int = 3000) -> str:
    """Load a file's content, truncated to max_chars."""
    try:
        if not path.exists():
            return ""
        content = path.read_text()
        if len(content) > max_chars:
            return content[:max_chars] + "\n[...truncated]"
        return content
    except OSError:
        return ""
