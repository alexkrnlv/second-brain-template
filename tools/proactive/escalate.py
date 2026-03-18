"""Claude escalation - invoke claude -p to draft contextual responses.

v1: per-event escalation for HIGH/CRITICAL contacts (escalate_to_claude).
v2: per-cycle batch analysis (analyze_cycle) - all events + triggers + context.
"""

from __future__ import annotations

import asyncio
import json
import logging
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from event import Event

# Optional: Memory fragment store
_MEMORY_SERVER_DIR = str(Path(__file__).resolve().parent.parent / "memory-server")
if _MEMORY_SERVER_DIR not in sys.path:
    sys.path.insert(0, _MEMORY_SERVER_DIR)

log = logging.getLogger("heartbeat.escalate")

# Auto-detect the claude CLI path. Falls back to "claude" (on PATH).
CLAUDE_PATH = shutil.which("claude") or "/opt/homebrew/bin/claude"
# Auto-detect the second-brain repo root (two levels up from this file)
SECOND_BRAIN_DIR = Path(__file__).resolve().parent.parent.parent
MEMORY_DB_PATH = Path(__file__).parent.parent / "memory-server" / "memory.db"


async def escalate_to_claude(event: Event, config: dict[str, Any]) -> dict[str, Any] | None:
    """Invoke Claude to draft a contextual response for the event.

    Returns {"text": "draft reply", "action_type": "...", "action_target": {...}}
    or None if Claude fails.
    """
    prompt = _build_prompt(event)

    try:
        proc = await asyncio.create_subprocess_exec(
            CLAUDE_PATH, "-p",
            "--output-format", "json",
            "--permission-mode", "bypassPermissions",
            "--max-turns", "3",
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=str(SECOND_BRAIN_DIR),
            limit=10 * 1024 * 1024,
        )

        stdout, stderr = await asyncio.wait_for(
            proc.communicate(input=prompt.encode()),
            timeout=120,
        )
    except asyncio.TimeoutError:
        log.error("Claude escalation timed out (120s)")
        try:
            proc.kill()
        except Exception:
            pass
        return None
    except Exception as e:
        log.error("Claude escalation failed: %s", e)
        return None

    if proc.returncode != 0:
        err = stderr.decode()[:200] if stderr else "unknown error"
        log.error("Claude returned exit code %d: %s", proc.returncode, err)
        return None

    # Parse Claude's JSON output
    raw = stdout.decode().strip()
    try:
        result = json.loads(raw)
        result_text = result.get("result", raw)
    except json.JSONDecodeError:
        result_text = raw

    # Try to parse structured response from Claude
    try:
        draft = json.loads(result_text)
        if isinstance(draft, dict) and "text" in draft:
            return draft
    except (json.JSONDecodeError, TypeError):
        pass

    # Fallback: treat entire output as draft text
    if result_text and len(result_text) > 5:
        return {
            "text": result_text,
            "action_type": _infer_action_type(event),
            "action_target": event.payload,
            "reasoning": "Claude output was not structured JSON, using raw text",
        }

    return None


def _recall_memory_context(event: Event) -> str:
    """Recall relevant memory fragments for richer escalation context.

    Requires a memory-server module. Silently returns empty string if not available.
    """
    try:
        import db as memory_db
        conn = memory_db.get_db(str(MEMORY_DB_PATH))

        fragments = []

        # Recall recent interactions with this contact
        if event.contact_name:
            contact_frags = memory_db.recall(conn, query=event.contact_name, limit=5)
            fragments.extend(contact_frags)

        # Recall context related to the event topic/summary
        keywords = event.summary.split()[:5]
        if keywords:
            topic_frags = memory_db.recall(conn, query=" ".join(keywords), limit=5)
            # Deduplicate
            existing_ids = {f["id"] for f in fragments}
            for f in topic_frags:
                if f["id"] not in existing_ids:
                    fragments.append(f)

        conn.close()

        if not fragments:
            return ""

        lines = [f"- [{f['type']}] {f['content']}" for f in fragments[:8]]
        return "\nMEMORY CONTEXT (past interactions & decisions):\n" + "\n".join(lines) + "\n"
    except Exception as e:
        log.debug("Memory recall failed (non-critical): %s", e)
        return ""


def _build_prompt(event: Event) -> str:
    """Build a focused prompt for Claude to draft a response."""
    # Try to find person file for extra context
    person_context = ""
    if event.contact_name:
        slug = event.contact_name.lower().replace(" ", "-")
        person_file = SECOND_BRAIN_DIR / "warm" / "people" / f"{slug}.md"
        if person_file.exists():
            try:
                person_context = f"\nPERSON FILE ({event.contact_name}):\n{person_file.read_text()[:1000]}\n"
            except OSError:
                pass

    # Recall memory fragments for richer context
    memory_context = _recall_memory_context(event)

    # NOTE: Customize the system prompt below for your own voice/style.
    return f"""You are a Second Brain proactive assistant. A new event needs a drafted response on the user's behalf.

EVENT:
- Source: {event.source.value}
- Type: {event.event_type}
- From: {event.contact_name or 'unknown'}
- Channel: {event.channel or 'N/A'}
- Summary: {event.summary}
- Content: {json.dumps(event.payload, default=str)}
{person_context}{memory_context}
TASK: Draft a brief, contextual reply on the user's behalf.

RULES:
- Keep it concise (2-4 sentences max).
- Match a casual, direct communication style.
- If you need more context, read relevant files from hot/ or warm/ directories.

OUTPUT FORMAT (strict JSON, nothing else):
{{
  "text": "the draft reply text",
  "action_type": "{_infer_action_type(event)}",
  "action_target": {json.dumps(event.payload, default=str)},
  "reasoning": "one-line explanation of why this response"
}}

Output ONLY the JSON, nothing else."""


def _infer_action_type(event: Event) -> str:
    """Infer the action type from the event source."""
    mapping = {
        "slack": "slack_reply",
        "jira": "jira_comment",
        "email": "email_reply",
        "whatsapp": "whatsapp_reply",
    }
    return mapping.get(event.source.value, "unknown")


# ---------------------------------------------------------------------------
# v2: Per-cycle batch analysis
# ---------------------------------------------------------------------------

USAGE_LOG = Path(__file__).parent / "usage.log"


async def analyze_cycle(
    events: list[Event],
    triggers: list[Event],
    context_bundle: str,
    config: dict[str, Any],
) -> list[dict[str, Any]]:
    """Run one Claude call to analyze ALL events + triggers with full context.

    Returns a list of analysis dicts, one per event/trigger (matched by event_index).
    On failure, returns empty list (caller falls back to plain notifications).
    """
    all_items = events + triggers
    if not all_items:
        return []

    prompt = _build_cycle_prompt(all_items, context_bundle)
    log.info("analyze_cycle: %d events + %d triggers, prompt %d chars",
             len(events), len(triggers), len(prompt))

    try:
        proc = await asyncio.create_subprocess_exec(
            CLAUDE_PATH, "-p",
            "--output-format", "json",
            "--permission-mode", "bypassPermissions",
            "--max-turns", "1",
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=str(SECOND_BRAIN_DIR),
            limit=10 * 1024 * 1024,
        )

        stdout, stderr = await asyncio.wait_for(
            proc.communicate(input=prompt.encode()),
            timeout=90,
        )
    except asyncio.TimeoutError:
        log.error("analyze_cycle timed out (90s)")
        try:
            proc.kill()
        except Exception:
            pass
        _log_usage(len(all_items), 0, "timeout")
        return []
    except Exception as e:
        log.error("analyze_cycle failed: %s", e)
        _log_usage(len(all_items), 0, f"error: {e}")
        return []

    if proc.returncode != 0:
        err = stderr.decode()[:200] if stderr else "unknown"
        log.error("analyze_cycle exit code %d: %s", proc.returncode, err)
        _log_usage(len(all_items), 0, f"exit_code_{proc.returncode}")
        return []

    # Parse Claude JSON output
    raw = stdout.decode().strip()
    analyses = _parse_cycle_output(raw, len(all_items))

    _log_usage(len(all_items), len(analyses), "ok")
    log.info("analyze_cycle: got %d analyses for %d items", len(analyses), len(all_items))
    return analyses


def _build_cycle_prompt(items: list[Event], context_bundle: str) -> str:
    """Build the batch analysis prompt for Claude."""
    now = datetime.now(timezone.utc)

    events_block = "\n".join(
        f"{i+1}. {item.to_prompt_str()}"
        for i, item in enumerate(items)
    )

    # NOTE: Customize this prompt for your own name/style/preferences.
    return f"""You are an executive assistant for the Second Brain owner. Analyze incoming events, cross-reference with project context, and suggest concrete actions.

Today: {now.strftime('%Y-%m-%d')}, {now.strftime('%H:%M')} UTC.

=== EVENTS THIS CYCLE ===
{events_block}

=== CONTEXT ===
{context_bundle}

=== TASK ===
For EACH event above, provide:
1. what_it_is_about - One sentence explaining the substance (not just "X messaged you")
2. related_projects - Which active projects this relates to (if any)
3. related_events - Numbers of other connected events in this cycle (if any)
4. suggested_action - One of: reply / delegate / create_task / acknowledge / none / remind_later
5. draft_message - If action involves sending a message, draft it. Keep it casual, direct, short sentences.
6. action_type - One of: slack_reply / jira_comment / email_reply / whatsapp_reply / todoist_task / none
7. action_target - Routing info if known (channel_id, thread_ts, issue_key, email address, etc.) from the event content
8. priority_override - If your analysis changes the priority, state new priority (critical/high/medium/low) and why. Otherwise null.
9. notification_text - A rich, context-aware notification for Telegram. Include substance, project cross-refs, and any enrichment (booking refs, deadlines, attendee context). 2-4 lines max.

OUTPUT: JSON array only, no markdown fences, no explanation.
[{{"event_index": 1, "what_it_is_about": "...", "related_projects": "...", "related_events": [], "suggested_action": "...", "draft_message": "...", "action_type": "...", "action_target": {{}}, "priority_override": null, "notification_text": "..."}}]"""


def _parse_cycle_output(raw: str, expected_count: int) -> list[dict[str, Any]]:
    """Parse Claude's JSON output into a list of analysis dicts."""
    # First unwrap the claude -p JSON envelope
    result_text = raw
    try:
        envelope = json.loads(raw)
        if isinstance(envelope, dict) and "result" in envelope:
            result_text = envelope["result"]
    except json.JSONDecodeError:
        pass

    # Try to parse the analysis array
    try:
        analyses = json.loads(result_text)
        if isinstance(analyses, list):
            return analyses
    except json.JSONDecodeError:
        pass

    # Try to find JSON array in the text (Claude sometimes wraps in markdown)
    import re
    match = re.search(r'\[[\s\S]*\]', result_text)
    if match:
        try:
            analyses = json.loads(match.group())
            if isinstance(analyses, list):
                return analyses
        except json.JSONDecodeError:
            pass

    log.warning("Failed to parse cycle output (%d chars)", len(raw))
    return []


def _log_usage(item_count: int, analysis_count: int, status: str) -> None:
    """Append a usage line to usage.log for cost tracking."""
    try:
        now = datetime.now(timezone.utc).isoformat()
        line = f"{now} | items={item_count} | analyses={analysis_count} | status={status}\n"
        with open(USAGE_LOG, "a") as f:
            f.write(line)
    except Exception:
        pass
