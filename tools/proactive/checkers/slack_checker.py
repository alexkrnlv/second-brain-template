"""Slack checker - detects new DMs and @mentions.

Uses the xoxc user token (from .mcp.json) for reading DMs and channel history.
The bot token (from secrets/slack.env) is used only for sending.
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

import httpx

from event import Event, EventSource, EventPriority, TriageAction
from checkers import BaseChecker, register
from config import get_contact_priority

log = logging.getLogger("heartbeat.slack")

SLACK_API = "https://slack.com/api"


@register("slack")
class SlackChecker(BaseChecker):
    """Check Slack for new DMs and @mentions in channels."""

    def _headers(self) -> dict[str, str]:
        xoxc = self.config.get("slack_xoxc_token", "")
        xoxd = self.config.get("slack_xoxd_token", "")
        h: dict[str, str] = {"Authorization": f"Bearer {xoxc}"}
        if xoxd:
            h["Cookie"] = f"d={xoxd}"
        return h

    async def check(self) -> list[Event]:
        if not self.config.get("slack_xoxc_token"):
            log.warning("No Slack xoxc token configured")
            return []

        self_user_id = self.config.get("slack_self_user_id", "")
        last_ts = self.state.get("latest_ts", "0")
        events: list[Event] = []

        # Cache user info for name lookups
        user_cache: dict[str, str] = self.state.get("user_cache", {})

        async with httpx.AsyncClient(timeout=15) as client:
            # 1. Check DM channels
            dm_events = await self._check_dms(client, last_ts, self_user_id, user_cache)
            events.extend(dm_events)

            # 2. Check for @mentions in channels
            mention_events = await self._check_mentions(client, last_ts, self_user_id, user_cache)
            events.extend(mention_events)

        log.info("Slack: %d events (DMs: %d, mentions: %d)",
                 len(events), len(dm_events), len(mention_events))
        return events

    async def _check_dms(
        self,
        client: httpx.AsyncClient,
        last_ts: str,
        self_user_id: str,
        user_cache: dict[str, str],
    ) -> list[Event]:
        """Check all DM channels for new messages not from the user."""
        events: list[Event] = []
        headers = self._headers()

        try:
            resp = await client.get(
                f"{SLACK_API}/conversations.list",
                params={"types": "im", "limit": 50, "exclude_archived": "true"},
                headers=headers,
            )
            data = resp.json()
            if not data.get("ok"):
                log.error("Slack conversations.list failed: %s", data.get("error"))
                return []
        except Exception as e:
            log.error("Slack API error (conversations.list): %s", e)
            return []

        channels = data.get("channels", [])

        for ch in channels:
            ch_id = ch["id"]
            ch_user = ch.get("user", "")

            # Skip self DM (bot)
            if ch_user == self_user_id:
                continue

            try:
                resp = await client.get(
                    f"{SLACK_API}/conversations.history",
                    params={"channel": ch_id, "oldest": last_ts, "limit": 5},
                    headers=headers,
                )
                hist = resp.json()
                if not hist.get("ok"):
                    continue
            except Exception:
                continue

            for msg in hist.get("messages", []):
                sender = msg.get("user", "")
                # Skip own messages and bot messages
                if sender == self_user_id or msg.get("bot_id"):
                    continue

                text = msg.get("text", "")[:200]
                ts = msg.get("ts", "")

                # Resolve sender name
                name = await self._get_user_name(client, sender, user_cache)

                # Determine priority from contact list
                priority_level = get_contact_priority(self.config, name)
                if priority_level == "critical":
                    priority = EventPriority.CRITICAL
                    triage = TriageAction.ESCALATE
                elif priority_level == "high":
                    priority = EventPriority.HIGH
                    triage = TriageAction.ESCALATE
                elif priority_level == "medium":
                    priority = EventPriority.MEDIUM
                    triage = TriageAction.NOTIFY
                else:
                    priority = EventPriority.LOW
                    triage = TriageAction.NOTIFY

                events.append(Event(
                    source=EventSource.SLACK,
                    event_type="unread_dm",
                    priority=priority,
                    summary=f"Slack DM: {text}" if len(text) < 80 else f"Slack DM: {text[:77]}...",
                    payload={
                        "channel": ch_id,
                        "thread_ts": ts,
                        "sender_id": sender,
                        "text": text,
                    },
                    triage=triage,
                    event_id=f"slack:dm:{sender}:{ts}",
                    contact_name=name,
                    channel=ch_id,
                ))

        return events

    async def _check_mentions(
        self,
        client: httpx.AsyncClient,
        last_ts: str,
        self_user_id: str,
        user_cache: dict[str, str],
    ) -> list[Event]:
        """Check public channels for @mentions of the user."""
        events: list[Event] = []
        headers = self._headers()

        # Default channels to ignore (customize in PROACTIVE.md)
        ignore_channels = {"general", "random"}
        channel_rules = self.config.get("rules", {}).get("channels", {}).get("slack", {})
        ignore_str = " ".join(channel_rules.get("ignore", []))
        for name in ignore_channels.copy():
            if name in ignore_str.lower():
                pass  # already in ignore set

        try:
            resp = await client.get(
                f"{SLACK_API}/conversations.list",
                params={"types": "public_channel", "limit": 100, "exclude_archived": "true"},
                headers=headers,
            )
            data = resp.json()
            if not data.get("ok"):
                return []
        except Exception:
            return []

        for ch in data.get("channels", []):
            ch_name = ch.get("name", "")
            ch_id = ch["id"]

            # Skip ignored channels
            if ch_name.lower() in ignore_channels:
                continue

            # Only check channels the user is a member of
            if not ch.get("is_member"):
                continue

            try:
                resp = await client.get(
                    f"{SLACK_API}/conversations.history",
                    params={"channel": ch_id, "oldest": last_ts, "limit": 10},
                    headers=headers,
                )
                hist = resp.json()
                if not hist.get("ok"):
                    continue
            except Exception:
                continue

            for msg in hist.get("messages", []):
                text = msg.get("text", "")
                sender = msg.get("user", "")

                # Skip own messages
                if sender == self_user_id:
                    continue

                # Check for @mention of the user
                if f"<@{self_user_id}>" not in text:
                    continue

                ts = msg.get("ts", "")
                name = await self._get_user_name(client, sender, user_cache)
                clean_text = text.replace(f"<@{self_user_id}>", "@you")[:200]

                events.append(Event(
                    source=EventSource.SLACK,
                    event_type="mention",
                    priority=EventPriority.MEDIUM,
                    summary=f"#{ch_name}: {clean_text}" if len(clean_text) < 80 else f"#{ch_name}: {clean_text[:77]}...",
                    payload={
                        "channel": ch_id,
                        "channel_name": ch_name,
                        "thread_ts": ts,
                        "sender_id": sender,
                        "text": clean_text,
                    },
                    triage=TriageAction.NOTIFY,
                    event_id=f"slack:mention:{ch_id}:{ts}",
                    contact_name=name,
                    channel=ch_name,
                ))

        return events

    async def _get_user_name(
        self,
        client: httpx.AsyncClient,
        user_id: str,
        cache: dict[str, str],
    ) -> str:
        """Resolve a Slack user ID to a display name."""
        if user_id in cache:
            return cache[user_id]

        try:
            resp = await client.get(
                f"{SLACK_API}/users.info",
                params={"user": user_id},
                headers=self._headers(),
            )
            data = resp.json()
            if data.get("ok"):
                user = data["user"]
                name = (
                    user.get("profile", {}).get("display_name")
                    or user.get("real_name")
                    or user.get("name", user_id)
                )
                cache[user_id] = name
                return name
        except Exception:
            pass

        cache[user_id] = user_id
        return user_id

    def update_state(self, events: list[Event]) -> dict[str, Any]:
        # Find the latest timestamp from all events
        latest = self.state.get("latest_ts", "0")
        for e in events:
            ts = e.payload.get("thread_ts", "")
            if ts and ts > latest:
                latest = ts

        # If no events, keep old timestamp but update last_check
        return {
            "latest_ts": latest,
            "last_check": datetime.now(timezone.utc).isoformat(),
            "user_cache": self.state.get("user_cache", {}),
        }
