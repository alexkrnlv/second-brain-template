# Sync State

This directory maintains temporal context for the system.

## Files

### sessions.json
Tracks:
- **Current session** — what's happening right now
- **Last session** — what happened last time (for continuity)
- **Data pull history** — when each data source was last checked (for time-window calculations)
- **Connected services** — which MCP integrations are active

### person-tracking.json
Lightweight tracking for all contacts:
- `last_contact` — when you last interacted
- `interaction_frequency` — how often you should be in touch
- `needs_attention` — flag for overdue contacts
- `next_action` — what's pending with this person

## How It Works

Commands like `/start-day` read `sessions.json` to know "what's new since last time" and calculate the correct time window for data source queries. This prevents duplicate processing and ensures nothing is missed across days or weekends.
