# Second Brain

Personal knowledge management and automation system powered by Claude Code.

## What is This?

A comprehensive system that:
- Captures context without requiring conscious effort
- Maintains knowledge that compounds over time
- Handles execution, not just planning
- Scales across multiple areas of your life
- Provides operational support through AI automation

## Quick Start

1. Open Claude Code in this directory
2. Say: **"Run the onboarding from ONBOARD.md"**
3. Claude will walk you through setting up your identity, goals, key people, and service connections
4. After onboarding, start your day with "good morning" or `/start-day`

## Daily Workflow

- **Morning:** `/start-day` — Get a full briefing and action queue
- **During the day:** Talk naturally, ask questions, drop files in `INBOX/`
- **Evening:** `/end-day` — Close out the day and prep for tomorrow
- **End of any session:** `/finish-session` — Save what was discussed

## Available Commands

| Command | When to Use | What It Does |
|---------|-------------|--------------|
| `/start-day` | Morning | Full briefing + action queue |
| `/end-day` | Evening | Close out day, tomorrow preview |
| `/finish-session` | End of any session | Extract and save knowledge |
| `/prep-meeting [name]` | Before meetings | Deep brief with attendee context |
| `/follow-up [person]` | Check on someone | Status + draft follow-up |
| `/draft-reply [context]` | Reply to messages | Contextual draft reply |
| `/plan-week` | Sunday/Monday | Weekly planning and maintenance |
| `/organize-brain` | Weekly | Validate, clean, organize |
| `/process-inbox` | When INBOX has files | Process file drops |

## Structure

The system organizes itself. You don't need to think about where files go.

```
hot/        — Always loaded (identity, goals, priorities)
warm/       — On-demand (people, projects, decisions, meetings)
cold/       — Archive (older content, searchable)
INBOX/      — Drop files here for processing
```

## Integrations

During onboarding, you'll connect your services (email, calendar, messaging, task manager). The system works with whatever you have — start with one or two and add more over time.

---

**Inspired by:** Obie Fernandez's Claude Code executive assistant system
