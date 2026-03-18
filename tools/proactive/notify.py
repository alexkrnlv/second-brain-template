"""Telegram notification sender for the Proactive Layer.

Uses raw HTTP to Telegram Bot API via httpx (NOT python-telegram-bot)
to avoid conflicting with the bot's polling loop.

v2 additions: send_rich_notification, send_batch_summary
"""

from __future__ import annotations

import time
import logging
from typing import Any

import httpx

from event import Event, EventPriority, EventSource

log = logging.getLogger("heartbeat.notify")

PRIORITY_EMOJI = {
    EventPriority.CRITICAL: "\U0001f534",  # red circle
    EventPriority.HIGH: "\U0001f7e0",      # orange circle
    EventPriority.MEDIUM: "\U0001f7e1",    # yellow circle
    EventPriority.LOW: "\u26aa",           # white circle
}

SOURCE_EMOJI = {
    EventSource.SLACK: "\U0001f4ac",       # speech bubble
    EventSource.JIRA: "\U0001f3ab",        # ticket
    EventSource.EMAIL: "\U0001f4e7",       # email
    EventSource.WHATSAPP: "\U0001f4f1",    # phone
    EventSource.TODOIST: "\u2705",         # check
    EventSource.CALENDAR: "\U0001f4c5",    # calendar
    EventSource.PROACTIVE: "\U0001f4a1",   # light bulb
}


async def send_notification(config: dict[str, Any], event: Event) -> bool:
    """Send a notification with optional Mute button. Returns True on success."""
    # Configure your Telegram bot token and chat ID in tools/telegram-bot/.env
    token = config.get("telegram_bot_token", "")
    chat_id = config.get("telegram_chat_id", "")
    if not token or not chat_id:
        log.error("Telegram credentials missing - configure tools/telegram-bot/.env")
        return False

    p_emoji = PRIORITY_EMOJI.get(event.priority, "")
    s_emoji = SOURCE_EMOJI.get(event.source, "")

    if event.contact_name:
        text = f"{p_emoji}{s_emoji} [{event.contact_name}] {event.summary}"
    else:
        text = f"{p_emoji}{s_emoji} {event.summary}"

    # Add Mute button if there's a contact to mute
    keyboard = None
    if event.contact_name:
        slug = event.contact_name.lower().replace(" ", "-")
        keyboard = {
            "inline_keyboard": [[
                {"text": "Mute 24h", "callback_data": f"mute:{slug}:24h"},
            ]]
        }

    return await _send_message(token, chat_id, text, reply_markup=keyboard)


async def send_approval_request(
    config: dict[str, Any],
    event: Event,
    draft: dict[str, Any],
) -> str | None:
    """Send notification with inline keyboard for approve/edit/skip.

    Returns approval_id on success, None on failure.
    """
    token = config.get("telegram_bot_token", "")
    chat_id = config.get("telegram_chat_id", "")
    if not token or not chat_id:
        log.error("Telegram credentials missing")
        return None

    approval_id = f"pa_{int(time.time())}_{abs(hash(event.event_id)) % 10000}"

    p_emoji = PRIORITY_EMOJI.get(event.priority, "")
    s_emoji = SOURCE_EMOJI.get(event.source, "")

    header = f"{p_emoji}{s_emoji} Action needed"
    if event.contact_name:
        header += f" - {event.contact_name}"

    draft_text = draft.get("text", "")[:3000]
    text = f"{header}\n\n{event.summary}\n\nDraft reply:\n{draft_text}"

    keyboard = {
        "inline_keyboard": [[
            {"text": "Send", "callback_data": f"approve:{approval_id}"},
            {"text": "Edit", "callback_data": f"edit:{approval_id}"},
            {"text": "Skip", "callback_data": f"skip:{approval_id}"},
        ]]
    }

    ok = await _send_message(token, chat_id, text, reply_markup=keyboard)
    return approval_id if ok else None


async def _send_message(
    token: str,
    chat_id: str,
    text: str,
    reply_markup: dict | None = None,
) -> bool:
    """POST to Telegram Bot API sendMessage endpoint."""
    payload: dict[str, Any] = {
        "chat_id": chat_id,
        "text": text,
    }
    if reply_markup:
        payload["reply_markup"] = reply_markup

    try:
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"https://api.telegram.org/bot{token}/sendMessage",
                json=payload,
                timeout=10,
            )
            data = resp.json()
            if not data.get("ok"):
                log.error("Telegram API error: %s", data.get("description", "unknown"))
                return False
            return True
    except Exception as e:
        log.error("Failed to send Telegram message: %s", e)
        return False


# ---------------------------------------------------------------------------
# v2: Rich notifications with Claude analysis
# ---------------------------------------------------------------------------


async def send_rich_notification(
    config: dict[str, Any],
    event: Event,
    analysis: dict[str, Any],
) -> str | None:
    """Send a context-enriched notification with action buttons.

    Returns approval_id if the notification has an actionable draft, else None.
    """
    token = config.get("telegram_bot_token", "")
    chat_id = config.get("telegram_chat_id", "")
    if not token or not chat_id:
        log.error("Telegram credentials missing")
        return None

    # Use priority_override if Claude changed it
    priority_str = analysis.get("priority_override")
    if priority_str and isinstance(priority_str, str):
        try:
            priority = EventPriority(priority_str.lower())
        except ValueError:
            priority = event.priority
    else:
        priority = event.priority

    p_emoji = PRIORITY_EMOJI.get(priority, "")
    s_emoji = SOURCE_EMOJI.get(event.source, "")

    # Build rich notification text from Claude's analysis
    notif_text = analysis.get("notification_text", "")
    if not notif_text:
        # Fallback: construct from analysis fields
        about = analysis.get("what_it_is_about", event.summary)
        notif_text = about

    # Header line
    source_label = event.source.value.upper()
    header = f"{p_emoji}{s_emoji} {source_label}"
    if event.contact_name:
        header += f" - {event.contact_name}"

    text = f"{header}\n{notif_text}"

    # Related projects
    related = analysis.get("related_projects")
    if related and related != "none" and related != "None":
        text += f"\nProject: {related}"

    # If there's a draft message, show it with action buttons
    draft = analysis.get("draft_message", "")
    suggested = analysis.get("suggested_action", "none")

    if draft and suggested in ("reply", "delegate", "acknowledge"):
        text += f"\n\nDraft:\n{draft[:2000]}"

        approval_id = f"pa_{int(time.time())}_{abs(hash(event.event_id)) % 10000}"
        keyboard = {
            "inline_keyboard": [[
                {"text": "Send", "callback_data": f"approve:{approval_id}"},
                {"text": "Edit", "callback_data": f"edit:{approval_id}"},
                {"text": "Skip", "callback_data": f"skip:{approval_id}"},
            ]]
        }

        ok = await _send_message(token, chat_id, text, reply_markup=keyboard)
        return approval_id if ok else None
    else:
        # No action needed - just send the notification
        await _send_message(token, chat_id, text)
        return None


async def send_batch_summary(
    config: dict[str, Any],
    items: list[tuple[Event, dict[str, Any]]],
) -> str | None:
    """Send a combined summary when 4+ items arrive in one cycle.

    Returns batch_id for batch approval, or None.
    """
    token = config.get("telegram_bot_token", "")
    chat_id = config.get("telegram_chat_id", "")
    if not token or not chat_id:
        return None

    batch_id = f"batch_{int(time.time())}"

    lines = [f"\U0001f4cb {len(items)} updates this cycle:\n"]
    actionable_count = 0

    for i, (event, analysis) in enumerate(items, 1):
        p_emoji = PRIORITY_EMOJI.get(event.priority, "")
        s_emoji = SOURCE_EMOJI.get(event.source, "")
        about = analysis.get("what_it_is_about", event.summary)[:100]
        suggested = analysis.get("suggested_action", "none")

        action_marker = ""
        if suggested in ("reply", "delegate", "acknowledge"):
            action_marker = " [action]"
            actionable_count += 1

        lines.append(f"{i}. {p_emoji}{s_emoji} {about}{action_marker}")

    # Cross-event correlations
    correlations = _find_correlations(items)
    if correlations:
        lines.append(f"\nConnected: {correlations}")

    text = "\n".join(lines)

    if actionable_count > 0:
        keyboard = {
            "inline_keyboard": [[
                {"text": f"Review All ({actionable_count})", "callback_data": f"review:{batch_id}"},
                {"text": "Skip All", "callback_data": f"skip_all:{batch_id}"},
            ]]
        }
        ok = await _send_message(token, chat_id, text, reply_markup=keyboard)
        return batch_id if ok else None
    else:
        await _send_message(token, chat_id, text)
        return None


def _find_correlations(items: list[tuple[Event, dict[str, Any]]]) -> str:
    """Find cross-event correlations from Claude's related_events field."""
    groups: dict[str, list[int]] = {}
    for i, (event, analysis) in enumerate(items, 1):
        related = analysis.get("related_events", [])
        if related and isinstance(related, list):
            key = ",".join(str(r) for r in sorted(set(related + [i])))
            groups.setdefault(key, []).append(i)

    if not groups:
        return ""

    parts = []
    for indices in groups.values():
        if len(indices) >= 2:
            nums = " & ".join(f"#{i}" for i in sorted(set(indices)))
            parts.append(nums)

    return ", ".join(parts) if parts else ""
