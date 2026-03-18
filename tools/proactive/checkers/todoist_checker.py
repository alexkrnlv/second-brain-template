"""Todoist checker - detects overdue tasks and tasks due soon."""

from __future__ import annotations

import logging
from datetime import datetime, timezone, timedelta
from typing import Any

import httpx

from event import Event, EventSource, EventPriority, TriageAction
from checkers import BaseChecker, register

log = logging.getLogger("heartbeat.todoist")

TODOIST_API = "https://api.todoist.com/api/v1"


@register("todoist")
class TodoistChecker(BaseChecker):

    async def check(self) -> list[Event]:
        token = self.config.get("todoist_api_token", "")
        if not token:
            log.warning("No Todoist API token configured")
            return []

        events: list[Event] = []

        try:
            async with httpx.AsyncClient() as client:
                # Fetch overdue + today's tasks (unified API v1)
                resp = await client.get(
                    f"{TODOIST_API}/tasks",
                    params={"filter": "overdue | today"},
                    headers={"Authorization": f"Bearer {token}"},
                    timeout=15,
                )
                resp.raise_for_status()
                data = resp.json()
                # v1 returns {results: [...], next_cursor: ...}
                tasks = data.get("results", []) if isinstance(data, dict) else data
        except Exception as e:
            log.error("Todoist API error: %s", e)
            return []

        now = datetime.now(timezone.utc)

        for task in tasks:
            task_id = task.get("id", "")
            content = task.get("content", "")
            due = task.get("due")
            if not due:
                continue

            due_str = due.get("datetime") or due.get("date", "")
            if not due_str:
                continue

            # Parse due date
            try:
                if "T" in due_str:
                    due_dt = datetime.fromisoformat(due_str.replace("Z", "+00:00"))
                else:
                    due_dt = datetime.strptime(due_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
            except ValueError:
                continue

            event_id = f"todoist:task:{task_id}"

            # Overdue
            if due_dt < now:
                due_display = due_str[:16] if "T" in due_str else due_str
                events.append(Event(
                    source=EventSource.TODOIST,
                    event_type="overdue_task",
                    priority=EventPriority.HIGH,
                    summary=f"Overdue: {content} (was due {due_display})",
                    payload={"task_id": task_id, "content": content, "due": due_str},
                    triage=TriageAction.NOTIFY,
                    event_id=event_id,
                ))
            # Due within 2 hours
            elif due_dt - now < timedelta(hours=2):
                due_time = due_dt.strftime("%H:%M") if "T" in due_str else "today"
                events.append(Event(
                    source=EventSource.TODOIST,
                    event_type="due_soon",
                    priority=EventPriority.MEDIUM,
                    summary=f"Due soon ({due_time}): {content}",
                    payload={"task_id": task_id, "content": content, "due": due_str},
                    triage=TriageAction.NOTIFY,
                    event_id=event_id,
                ))

        log.info("Todoist: %d tasks found, %d events", len(tasks), len(events))
        return events

    def update_state(self, events: list[Event]) -> dict[str, Any]:
        return {
            "last_check": datetime.now(timezone.utc).isoformat(),
        }
