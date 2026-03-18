"""Action executors - send approved messages via direct API calls.

These are called when the user approves a draft reply via the Telegram inline keyboard.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

import httpx

log = logging.getLogger("heartbeat.actions")

# Auto-detect the second-brain repo root (two levels up from this file)
SECOND_BRAIN_DIR = Path(__file__).resolve().parent.parent.parent


async def execute_action(action_type: str, action_target: dict[str, Any], text: str) -> str:
    """Execute an approved action. Returns a status message."""
    executors = {
        "slack_reply": _send_slack,
        "jira_comment": _send_jira_comment,
        "whatsapp_reply": _send_whatsapp,
        "email_reply": _email_not_supported,
    }

    executor = executors.get(action_type)
    if not executor:
        return f"Unknown action type: {action_type}"

    try:
        return await executor(action_target, text)
    except Exception as e:
        log.error("Action %s failed: %s", action_type, e)
        return f"Failed: {e}"


async def _send_slack(target: dict[str, Any], text: str) -> str:
    """Send a Slack message via bot token."""
    # Load bot token from secrets/slack.env
    slack_env = SECOND_BRAIN_DIR / "secrets" / "slack.env"
    token = ""
    if slack_env.exists():
        for line in slack_env.read_text().splitlines():
            if line.startswith("SLACK_BOT_TOKEN="):
                token = line.split("=", 1)[1].strip()

    if not token:
        return "Slack bot token not found - configure secrets/slack.env"

    channel = target.get("channel", "")
    thread_ts = target.get("thread_ts")

    if not channel:
        return "No Slack channel specified"

    payload: dict[str, Any] = {
        "channel": channel,
        "text": text,
    }
    if thread_ts:
        payload["thread_ts"] = thread_ts

    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.post(
            "https://slack.com/api/chat.postMessage",
            json=payload,
            headers={"Authorization": f"Bearer {token}"},
        )
        data = resp.json()

    if data.get("ok"):
        return f"Sent to Slack ({channel})"
    return f"Slack error: {data.get('error', 'unknown')}"


async def _send_jira_comment(target: dict[str, Any], text: str) -> str:
    """Add a comment to a Jira issue."""
    import base64

    cj_path = Path.home() / ".claude.json"
    if not cj_path.exists():
        return "~/.claude.json not found - configure Jira credentials"

    cj = json.loads(cj_path.read_text())
    atl = cj.get("mcpServers", {}).get("atlassian", {}).get("env", {})
    url = atl.get("JIRA_URL", "")
    username = atl.get("JIRA_USERNAME", "")
    token = atl.get("JIRA_API_TOKEN", "")

    if not all([url, username, token]):
        return "Jira credentials incomplete in ~/.claude.json"

    issue_key = target.get("issue_key", "")
    if not issue_key:
        return "No issue key specified"

    auth = base64.b64encode(f"{username}:{token}".encode()).decode()

    # Jira uses ADF (Atlassian Document Format) for comments
    body = {
        "body": {
            "type": "doc",
            "version": 1,
            "content": [
                {
                    "type": "paragraph",
                    "content": [{"type": "text", "text": text}],
                }
            ],
        }
    }

    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.post(
            f"{url.rstrip('/')}/rest/api/3/issue/{issue_key}/comment",
            json=body,
            headers={
                "Authorization": f"Basic {auth}",
                "Content-Type": "application/json",
            },
        )

    if resp.status_code in (200, 201):
        return f"Comment added to {issue_key}"
    return f"Jira error: {resp.status_code} {resp.text[:100]}"


async def _send_whatsapp(target: dict[str, Any], text: str) -> str:
    """Send a WhatsApp message via the bridge HTTP API on port 8080."""
    chat_jid = target.get("chat_jid", "")
    if not chat_jid:
        return "No WhatsApp chat JID specified"

    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.post(
            "http://localhost:8080/send",
            json={"jid": chat_jid, "message": text},
        )

    if resp.status_code == 200:
        return "Sent via WhatsApp"
    return f"WhatsApp bridge error: {resp.status_code}"


async def _email_not_supported(target: dict[str, Any], text: str) -> str:
    """Email replies are too complex for direct API - suggest using /draftreply skill."""
    return "Email reply not yet supported. Use /draftreply in Telegram."
