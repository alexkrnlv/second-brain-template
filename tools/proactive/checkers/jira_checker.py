"""Jira checker - detects new comments, assignments, and status changes."""

from __future__ import annotations

import base64
import logging
from datetime import datetime, timezone, timedelta
from typing import Any

import httpx

from event import Event, EventSource, EventPriority, TriageAction
from checkers import BaseChecker, register

log = logging.getLogger("heartbeat.jira")


@register("jira")
class JiraChecker(BaseChecker):

    async def check(self) -> list[Event]:
        url = self.config.get("jira_url", "")
        username = self.config.get("jira_username", "")
        token = self.config.get("jira_api_token", "")
        if not all([url, username, token]):
            log.warning("Jira credentials incomplete")
            return []

        events: list[Event] = []
        auth = base64.b64encode(f"{username}:{token}".encode()).decode()
        headers = {
            "Authorization": f"Basic {auth}",
            "Accept": "application/json",
        }

        # Look back 10 minutes (overlaps with 5-min heartbeat for safety)
        since = self.state.get("last_updated_after")
        if not since:
            since = (datetime.now(timezone.utc) - timedelta(minutes=10)).strftime("%Y-%m-%d %H:%M")

        # JQL: issues assigned to or watched by the user, updated recently.
        # Configure your project key(s) in the JQL below, or remove the project filter
        # to monitor all projects.
        jql = (
            f'updated >= "{since}" '
            f'AND (assignee = "{username}" OR watcher = "{username}")'
        )

        try:
            async with httpx.AsyncClient(timeout=15) as client:
                resp = await client.get(
                    f"{url.rstrip('/')}/rest/api/3/search/jql",
                    params={
                        "jql": jql,
                        "fields": "summary,status,comment,assignee,updated,creator",
                        "maxResults": 20,
                    },
                    headers=headers,
                )
                resp.raise_for_status()
                data = resp.json()
        except Exception as e:
            log.error("Jira API error: %s", e)
            return []

        issues = data.get("issues", [])

        for issue in issues:
            key = issue.get("key", "")
            fields = issue.get("fields", {})
            summary = fields.get("summary", "")
            status = fields.get("status", {}).get("name", "")

            # Check for new comments
            comments = fields.get("comment", {}).get("comments", [])
            for comment in comments:
                author = comment.get("author", {})
                author_email = author.get("emailAddress", "")
                author_name = author.get("displayName", "")
                comment_body = _extract_text(comment.get("body", {}))
                created = comment.get("created", "")

                # Skip own comments
                if author_email == username:
                    continue

                # Check if comment is recent (within last 10 min)
                try:
                    created_dt = datetime.fromisoformat(created.replace("Z", "+00:00"))
                    if created_dt < datetime.now(timezone.utc) - timedelta(minutes=10):
                        continue
                except (ValueError, TypeError):
                    continue

                # Check if it's a question (escalate) or just info (notify)
                is_question = "?" in comment_body
                triage = TriageAction.ESCALATE if is_question else TriageAction.NOTIFY
                priority = EventPriority.HIGH if is_question else EventPriority.MEDIUM

                short_body = comment_body[:150]
                events.append(Event(
                    source=EventSource.JIRA,
                    event_type="new_comment",
                    priority=priority,
                    summary=f"{key}: {author_name} commented - {short_body}",
                    payload={
                        "issue_key": key,
                        "issue_summary": summary,
                        "comment_author": author_name,
                        "comment_text": comment_body[:500],
                        "is_question": is_question,
                    },
                    triage=triage,
                    event_id=f"jira:comment:{key}:{comment.get('id', '')}",
                    contact_name=author_name,
                    channel=key,
                ))

        log.info("Jira: %d issues checked, %d events", len(issues), len(events))
        return events

    def update_state(self, events: list[Event]) -> dict[str, Any]:
        return {
            "last_updated_after": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"),
            "last_check": datetime.now(timezone.utc).isoformat(),
        }


def _extract_text(body: dict | str) -> str:
    """Extract plain text from Jira's Atlassian Document Format (ADF) body."""
    if isinstance(body, str):
        return body

    texts: list[str] = []

    def walk(node: dict | list):
        if isinstance(node, list):
            for item in node:
                walk(item)
            return
        if isinstance(node, dict):
            if node.get("type") == "text":
                texts.append(node.get("text", ""))
            for child in node.get("content", []):
                walk(child)

    walk(body)
    return " ".join(texts)
