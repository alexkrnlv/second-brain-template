"""Calendar checker - detects upcoming meetings via MS365 Graph API."""

from __future__ import annotations

import logging
from datetime import datetime, timezone, timedelta
from typing import Any

import httpx

from event import Event, EventSource, EventPriority, TriageAction
from checkers import BaseChecker, register

log = logging.getLogger("heartbeat.calendar")

GRAPH_API = "https://graph.microsoft.com/v1.0"


@register("calendar")
class CalendarChecker(BaseChecker):

    async def check(self) -> list[Event]:
        bearer = self.config.get("ms365_bearer", "")
        if not bearer:
            log.warning("No MS365 bearer token configured")
            return []

        now = datetime.now(timezone.utc)
        # Look 20 minutes ahead (gives buffer for 15-min-ahead notifications
        # since heartbeat runs every 5 min)
        window_end = now + timedelta(minutes=20)

        events: list[Event] = []
        notified_ids = set(self.state.get("notified_event_ids", []))

        try:
            async with httpx.AsyncClient() as client:
                resp = await client.get(
                    f"{GRAPH_API}/me/calendarView",
                    params={
                        "startDateTime": now.isoformat(),
                        "endDateTime": window_end.isoformat(),
                        "$select": "id,subject,start,end,isAllDay,location,onlineMeeting,webLink",
                        "$top": "10",
                    },
                    headers={"Authorization": f"Bearer {bearer}"},
                    timeout=15,
                )
                if resp.status_code == 401:
                    log.warning("MS365 token expired (401)")
                    return []
                resp.raise_for_status()
                data = resp.json()
        except Exception as e:
            log.error("MS365 Calendar API error: %s", e)
            return []

        for item in data.get("value", []):
            event_id_raw = item.get("id", "")

            # Skip all-day events
            if item.get("isAllDay"):
                continue

            # Skip already notified
            if event_id_raw in notified_ids:
                continue

            subject = item.get("subject", "(no title)")
            start_info = item.get("start", {})
            start_str = start_info.get("dateTime", "")

            # Parse start time
            try:
                # MS Graph returns times without timezone suffix but in UTC
                start_dt = datetime.fromisoformat(start_str.rstrip("Z")).replace(tzinfo=timezone.utc)
            except ValueError:
                continue

            # Skip events that already started
            if start_dt < now:
                continue

            minutes_until = int((start_dt - now).total_seconds() / 60)

            # Build summary
            time_str = start_dt.strftime("%H:%M")
            summary = f"Meeting in {minutes_until} min ({time_str}): {subject}"

            # Extract meeting link if present
            meeting_link = ""
            online = item.get("onlineMeeting")
            if online and online.get("joinUrl"):
                meeting_link = online["joinUrl"]

            location = item.get("location", {}).get("displayName", "")

            if meeting_link:
                summary += f"\n{meeting_link}"
            elif location:
                summary += f" - {location}"

            events.append(Event(
                source=EventSource.CALENDAR,
                event_type="upcoming_meeting",
                priority=EventPriority.MEDIUM,
                summary=summary,
                payload={
                    "event_id": event_id_raw,
                    "subject": subject,
                    "start": start_str,
                    "minutes_until": minutes_until,
                    "meeting_link": meeting_link,
                    "location": location,
                },
                triage=TriageAction.NOTIFY,
                event_id=f"calendar:meeting:{event_id_raw[:40]}",
            ))

        log.info("Calendar: %d upcoming events, %d new", len(data.get("value", [])), len(events))
        return events

    def update_state(self, events: list[Event]) -> dict[str, Any]:
        # Track which events we've already notified about
        notified = set(self.state.get("notified_event_ids", []))
        for evt in events:
            raw_id = evt.payload.get("event_id", "")
            if raw_id:
                notified.add(raw_id)

        # Prune old notified IDs (keep last 50)
        notified_list = list(notified)[-50:]

        return {
            "last_check": datetime.now(timezone.utc).isoformat(),
            "notified_event_ids": notified_list,
        }
