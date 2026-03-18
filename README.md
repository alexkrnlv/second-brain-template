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

- **Morning:** `/start-day` - Get a full briefing and action queue
- **During the day:** Talk naturally, ask questions, drop files in `INBOX/`
- **Evening:** `/end-day` - Close out the day and prep for tomorrow
- **End of any session:** `/finish-session` - Save what was discussed

## Available Commands

### Daily Operations

| Command | When to Use | What It Does |
|---------|-------------|--------------|
| `/start-day` | Morning | Full briefing + action queue |
| `/end-day` | Evening | Close out day, tomorrow preview |
| `/finish-session` | End of any session | Extract and save knowledge |

### Execution & Automation

| Command | When to Use | What It Does |
|---------|-------------|--------------|
| `/prep-meeting [name]` | Before meetings | Deep brief with attendee context |
| `/follow-up [person]` | Check on someone | Status + draft follow-up |
| `/draft-reply [context]` | Reply to messages | Contextual draft reply |
| `/check-in [person]` | Before 1:1s | Workload, open items, 1:1 agenda |
| `/send-update [who]` | Proactive updates | Compose and send status updates |
| `/find-time [person]` | Schedule meetings | Find mutual availability |
| `/weekly-report [audience]` | End of week | Auto-generate stakeholder report |
| `/review-actions` | Mid-day | Review and execute pending actions |
| `/daily-post` | Content creation | Generate social media posts from context |

### Maintenance

| Command | When to Use | What It Does |
|---------|-------------|--------------|
| `/plan-week` | Sunday/Monday | Weekly planning and maintenance |
| `/organize-brain` | Weekly | Validate, clean, organize |
| `/process-inbox` | When INBOX has files | Process file drops |

## Structure

The system organizes itself. You don't need to think about where files go.

```
hot/            - Always loaded (identity, goals, priorities, team)
warm/           - On-demand (people, projects, decisions, meetings)
  action-queue/ - Pending action chains awaiting your review
  content/      - Social media drafts and content
cold/           - Archive (older content, searchable)
INBOX/          - Drop files here for processing
```

## Advanced Features

### Fragment Memory (Optional)
A SQLite + FTS5 database that stores atomic facts, decisions, errors, and preferences. Complements the file-based tiers with structured, searchable long-term memory. Set up during onboarding if desired.

### Proactive Layer (Optional)
A lightweight heartbeat daemon that monitors your communication channels (Slack, email, calendar, etc.) every 5 minutes and alerts you via Telegram when something needs attention. Configure during onboarding.

## Integrations

During onboarding, you'll connect your services (email, calendar, messaging, task manager, project management). The system works with whatever you have - start with one or two and add more over time.

Supported services: Office365/Gmail, Google/iCloud/Outlook Calendar, Slack, Telegram, WhatsApp, Todoist, Jira, Confluence, Fireflies, and more.

---

**Inspired by:** Obie Fernandez's Claude Code executive assistant system
