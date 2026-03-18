"""Configuration loader for the Proactive Layer.

Parses PROACTIVE.md for rules and loads secrets from existing locations.
"""

from __future__ import annotations

import json
import os
import re
from datetime import datetime, time
from pathlib import Path
from typing import Any

# Auto-detect the second-brain repo root (two levels up from this file)
SECOND_BRAIN_DIR = Path(__file__).resolve().parent.parent.parent
CLAUDE_JSON = Path.home() / ".claude.json"


def load_config(proactive_md: Path) -> dict[str, Any]:
    """Load full config: PROACTIVE.md rules + secrets from various sources."""
    config: dict[str, Any] = {}

    # Parse PROACTIVE.md
    if proactive_md.exists():
        config["rules"] = _parse_proactive_md(proactive_md.read_text())
    else:
        config["rules"] = {}

    # Load secrets
    config.update(_load_secrets())

    return config


def _load_secrets() -> dict[str, Any]:
    """Load all secrets from their existing locations.

    Secrets are loaded from:
    - tools/telegram-bot/.env  (Telegram bot token + chat ID)
    - secrets/slack.env        (Slack bot token for sending)
    - .mcp.json                (Slack user token for reading)
    - ~/.claude.json           (Todoist, Jira, MS365, iCloud tokens)
    """
    secrets: dict[str, Any] = {}

    # Telegram bot token + chat ID
    tg_env = SECOND_BRAIN_DIR / "tools" / "telegram-bot" / ".env"
    if tg_env.exists():
        tg = _parse_env_file(tg_env)
        secrets["telegram_bot_token"] = tg.get("TELEGRAM_BOT_TOKEN", "")
        # ALLOWED_USER_IDS is the chat_id for DM notifications
        secrets["telegram_chat_id"] = tg.get("ALLOWED_USER_IDS", "").split(",")[0].strip()

    # Slack bot token (for sending)
    slack_env = SECOND_BRAIN_DIR / "secrets" / "slack.env"
    if slack_env.exists():
        sl = _parse_env_file(slack_env)
        secrets["slack_bot_token"] = sl.get("SLACK_BOT_TOKEN", "")

    # Slack user token from .mcp.json (for reading DMs - xoxc + xoxd cookie)
    mcp_json = SECOND_BRAIN_DIR / ".mcp.json"
    if mcp_json.exists():
        try:
            mcp = json.loads(mcp_json.read_text())
            slack_mcp_env = mcp.get("mcpServers", {}).get("slack", {}).get("env", {})
            secrets["slack_xoxc_token"] = slack_mcp_env.get("SLACK_MCP_XOXC_TOKEN", "")
            secrets["slack_xoxd_token"] = slack_mcp_env.get("SLACK_MCP_XOXD_TOKEN", "")
        except (json.JSONDecodeError, OSError):
            pass

    # Configure your own Slack user ID to filter out your own messages
    secrets["slack_self_user_id"] = os.environ.get("SLACK_SELF_USER_ID", "")

    # Tokens from ~/.claude.json
    if CLAUDE_JSON.exists():
        try:
            cj = json.loads(CLAUDE_JSON.read_text())
            servers = cj.get("mcpServers", {})

            # Todoist
            todoist_env = servers.get("todoist", {}).get("env", {})
            secrets["todoist_api_token"] = todoist_env.get("TODOIST_API_TOKEN", "")

            # Jira / Confluence
            atl_env = servers.get("atlassian", {}).get("env", {})
            secrets["jira_url"] = atl_env.get("JIRA_URL", "")
            secrets["jira_username"] = atl_env.get("JIRA_USERNAME", "")
            secrets["jira_api_token"] = atl_env.get("JIRA_API_TOKEN", "")

            # MS365 bearer token (refreshed every 15 min by launchd)
            ms365_headers = servers.get("ms365", {}).get("headers", {})
            secrets["ms365_bearer"] = ms365_headers.get("Authorization", "").removeprefix("Bearer ").strip()

            # iCloud CalDAV
            icloud_env = servers.get("icloud-calendar", {}).get("env", {})
            secrets["caldav_username"] = icloud_env.get("DAV_USERNAME", "")
            secrets["caldav_password"] = icloud_env.get("DAV_PASSWORD", "")

        except (json.JSONDecodeError, OSError):
            pass

    return secrets


def _parse_env_file(path: Path) -> dict[str, str]:
    """Parse a simple KEY=VALUE .env file."""
    result: dict[str, str] = {}
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" in line:
            key, _, value = line.partition("=")
            result[key.strip()] = value.strip()
    return result


def _parse_proactive_md(text: str) -> dict[str, Any]:
    """Parse PROACTIVE.md into a structured dict.

    Extracts sections, contact lists, and key-value rules from Markdown.
    Not a full Markdown parser - just enough for our config format.
    """
    rules: dict[str, Any] = {
        "active_hours": {},
        "channels": {},
        "contact_priorities": {},
    }

    current_h2 = ""
    current_h3 = ""

    for line in text.splitlines():
        line_stripped = line.strip()

        # Track sections
        if line_stripped.startswith("## "):
            current_h2 = line_stripped[3:].strip().lower()
            current_h3 = ""
            continue
        if line_stripped.startswith("### "):
            current_h3 = line_stripped[4:].strip().lower()
            continue

        if not line_stripped or line_stripped.startswith("#"):
            continue

        # Active hours section
        if current_h2 == "active hours":
            _parse_active_hours(line_stripped, rules["active_hours"])

        # Channel rules
        elif current_h2 in ("slack", "jira", "email", "whatsapp", "todoist", "calendar"):
            channel = current_h2
            rules["channels"].setdefault(channel, {"monitor": [], "ignore": [], "priority_contacts": [], "escalate_rule": "", "notify_rule": ""})
            _parse_channel_rule(line_stripped, rules["channels"][channel])

        elif current_h2 == "channel rules" and current_h3:
            channel = current_h3
            rules["channels"].setdefault(channel, {"monitor": [], "ignore": [], "priority_contacts": [], "escalate_rule": "", "notify_rule": ""})
            _parse_channel_rule(line_stripped, rules["channels"][channel])

        # Contact priorities
        elif current_h2 == "contact priority levels":
            _parse_contact_priority(line_stripped, rules["contact_priorities"])

    return rules


def _parse_active_hours(line: str, hours: dict) -> None:
    """Parse active hours line like 'Weekdays: 08:00 - 22:00'."""
    line_lower = line.lower()
    if line.startswith("- "):
        line = line[2:]
        line_lower = line.lower()

    match = re.search(r"(\d{2}:\d{2})\s*-\s*(\d{2}:\d{2})", line)
    if match:
        start_str, end_str = match.group(1), match.group(2)
        start = time.fromisoformat(start_str)
        end = time.fromisoformat(end_str)
        if "weekday" in line_lower:
            hours["weekday"] = {"start": start_str, "end": end_str}
        elif "weekend" in line_lower:
            hours["weekend"] = {"start": start_str, "end": end_str}

    if "timezone" in line_lower:
        tz_match = re.search(r"timezone:\s*(\S+)", line, re.IGNORECASE)
        if not tz_match:
            tz_match = re.search(r":\s*(\S+/\S+)", line)
        if tz_match:
            hours["timezone"] = tz_match.group(1)


def _parse_channel_rule(line: str, channel: dict) -> None:
    """Parse a channel rule line like '- Monitor: DMs, @mentions'."""
    if not line.startswith("- "):
        return
    line = line[2:]
    lower = line.lower()

    if lower.startswith("monitor:"):
        channel["monitor"].append(line.split(":", 1)[1].strip())
    elif lower.startswith("ignore:"):
        channel["ignore"].append(line.split(":", 1)[1].strip())
    elif lower.startswith("priority contacts") or lower.startswith("priority senders"):
        names = line.split(":", 1)[1].strip() if ":" in line else ""
        channel["priority_contacts"] = [n.strip() for n in names.split(",") if n.strip()]
    elif lower.startswith("escalate"):
        channel["escalate_rule"] = line.split(":", 1)[1].strip() if ":" in line else ""
    elif lower.startswith("notify"):
        channel["notify_rule"] = line.split(":", 1)[1].strip() if ":" in line else ""


def _parse_contact_priority(line: str, priorities: dict) -> None:
    """Parse contact priority line like '- CRITICAL: Partner Name (role)'."""
    if not line.startswith("- "):
        return
    line = line[2:]
    if ":" not in line:
        return
    level, names_str = line.split(":", 1)
    level = level.strip().lower()
    names = [n.strip().rstrip(")").split("(")[0].strip() for n in names_str.split(",")]
    for name in names:
        if name:
            priorities[name.lower()] = level


def is_active_hours(config: dict) -> bool:
    """Check if current time is within configured active hours."""
    rules = config.get("rules", {})
    hours = rules.get("active_hours", {})

    if not hours:
        return True  # No config = always active

    try:
        from zoneinfo import ZoneInfo
        tz_name = hours.get("timezone", "UTC")
        tz = ZoneInfo(tz_name)
        now = datetime.now(tz)
    except Exception:
        now = datetime.now()

    # Determine weekday/weekend
    is_weekend = now.weekday() >= 5
    period = hours.get("weekend" if is_weekend else "weekday", {})

    if not period:
        return True

    try:
        start = time.fromisoformat(period["start"])
        end = time.fromisoformat(period["end"])
        current = now.time()
        return start <= current <= end
    except (KeyError, ValueError):
        return True


def get_contact_priority(config: dict, name: str) -> str:
    """Look up a contact's priority level. Returns 'low' if not found."""
    priorities = config.get("rules", {}).get("contact_priorities", {})
    return priorities.get(name.lower(), "low")
