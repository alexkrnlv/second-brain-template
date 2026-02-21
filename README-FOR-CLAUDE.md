# Second Brain - Personal Knowledge & Automation System

This is a persistent knowledge repository AND cowork automation tool. It stores permanent knowledge, manages relationships, and **executes workflows** — drafting replies, prepping meetings, following up with people, and running daily operations.

## Core Principles
- **Knowledge + Execution** — not just storage, but actively doing work on the user's behalf
- The user never needs to think about file organization — the system handles everything
- All interactions are natural conversation
- Context compounds over time
- **Draft, don't auto-send** — all outbound messages require the user's approval

## Three-Tier Knowledge Architecture

### HOT Tier (`/hot/`) — Always Loaded
**Budget: <25KB total.** Loaded at the start of every session.

| File | Purpose |
|------|---------|
| `IDENTITY.md` | Who the user is — role, background, context |
| `GOALS.md` | Current direction and priorities |
| `REFERENCE.md` | Static info — IDs, addresses, phone numbers |
| `KEY-PEOPLE.md` | Family and close personal contacts |
| `ACTIVE-PROJECTS.md` | Current project statuses and milestones |
| `URGENT.md` | This week's priorities and daily tasks |

### WARM Tier (`/warm/`) — On-Demand
**Budget: <600KB total.** Loaded as needed during sessions.

| Folder | Purpose |
|--------|---------|
| `people/` | Individual person files — relationship management |
| `projects/` | Active project details, logs, context |
| `decisions/` | Decision records with reasoning |
| `meetings/` | Meeting notes and prep materials |
| `sessions/` | Session logs for continuity |
| `action-items/` | Detailed action items (URGENT.md and NEXT-WEEK.md) |
| `personal/` | Private life matters |
| `context/` | Contextual notes (direction, tools, focus) |
| `drafts/` | Queued draft messages awaiting review/send |

### COLD Tier (`/cold/`) — Archive
Archived content older than 6 weeks. Indexed in `cold/INDEX.md`.

## Data Sources (Direct MCP Access)

All data sources are queried directly via MCP. The exact set of connected services depends on what was configured during onboarding. Common integrations:

| Source | Capability |
|--------|------------|
| **Gmail (IMAP)** | Search, read, draft replies to email |
| **Google Calendar (CalDAV)** | Search events, check availability, daily calendar |
| **Telegram** | Read dialogs, draft and send messages |
| **Todoist** | Task management (source of truth for action items) |
| **Google Drive** | Search and reference documents |
| **Brave Search** | Web search — research, current events, fact-checking |
| **Chrome DevTools** | Browser automation — read/interact with web pages (requires Chrome open) |
| **Web Search** | Built-in web search (fallback if Brave not available) |

> **Note:** Not all sources may be connected. Commands gracefully skip unavailable sources. Check `.sync-state/sessions.json` for `connected_services` to see what's active.

### Email Attachments
When emails have attachments, use `scripts/fetch-attachment.py` to download them to `INBOX/`. See `.claude/docs/EMAIL-ATTACHMENTS.md` for the full protocol. Text extraction via IMAP `includeAttachmentText: true` is the fast path; binary download is for images, spreadsheets, and complex PDFs.

### Telegram Bot (Mobile Access)
If configured, `tools/telegram-bot/` provides a Telegram bot that bridges messages to Claude Code CLI. Users can run skills, send text/voice, and upload files from their phone. The bot runs as a macOS LaunchAgent (auto-starts on login).

## Skills (Slash Commands)

### Daily Operations
| Skill | When to Use | What It Does |
|-------|-------------|--------------|
| `/start-day` | Morning | Full briefing + Action Queue with draft replies |
| `/end-day` | Evening | Close out day, context sweep, tomorrow preview |
| `/finish-session` | End of any session | Extract and persist conversation knowledge |

### Execution & Automation
| Skill | When to Use | What It Does |
|-------|-------------|--------------|
| `/prep-meeting [name]` | Before any meeting | Deep brief with attendee context, talking points, open items |
| `/follow-up [person]` | Check on someone | Full status + draft follow-up message |
| `/draft-reply [context]` | Reply to email/message | Find message, load person context, draft contextual reply |

### Maintenance
| Skill | When to Use | What It Does |
|-------|-------------|--------------|
| `/plan-week` | Sunday/Monday | Weekly planning, archival, brain health |
| `/organize-brain` | Weekly or as needed | Validate, clean, detect duplicates/conflicts |
| `/process-inbox` | When INBOX has files | Process user's file drops |

## Proactive Memory

**After every significant conversation, automatically save relevant information without being asked.**

### What to Capture

| Information Type | Where to Save | Trigger |
|-----------------|---------------|---------|
| Action items | Todoist (with @SBS label) + `warm/action-items/` | Any task or commitment |
| Decisions made | `warm/decisions/` | Any choice with reasoning |
| New people | `warm/people/[name].md` + `person-tracking.json` | Any new person encountered |
| People updates | `warm/people/[name].md` | New info about existing contact |
| Project updates | `warm/projects/` + `hot/ACTIVE-PROJECTS.md` | Status changes, blockers |
| Meeting insights | `warm/meetings/` | After processing any meeting |
| User's background | `hot/IDENTITY.md` | When user shares career/skills context |
| Relationship dynamics | Person files | Reporting lines, introductions, team changes |
| Priority changes | `hot/URGENT.md` | Shifts in what matters this week |

### Deep Context Extraction

When processing ANY data source (meetings, emails, messages, etc.), always extract:
1. **People** — new names → create person file, existing → update last_contact
2. **Decisions** — "we decided", "approved", "let's go with" → decision record
3. **Relationships** — "reports to", "works with", "introduced by" → person files
4. **User's background** — career history, skills, projects → IDENTITY.md
5. **Project context** — status changes, blockers, milestones → project files
6. **Action items** — tasks, commitments, deadlines → Todoist + action-items

### Todoist Sync (CRITICAL)

**Todoist is the source of truth for action items.** All todos must be mirrored:
- When you extract action items → add to Todoist with @SBS label
- When syncing completed items → check Todoist for what's done
- Markdown files in `warm/action-items/` are the backup/detailed view

## Execution Philosophy

This system is a **cowork agent**, not just a filing cabinet. When the user needs something done:

1. **Draft communications** — Never send blindly. Draft → Present → User approves → Send
2. **Prep for meetings** — Load context, generate talking points, identify open items
3. **Follow up with people** — Check status, draft contextual follow-up, send on approval
4. **Track commitments** — What the user promised, what others owe them, deadlines approaching
5. **Cross-reference sources** — Connect message threads to email chains to meeting discussions

### Safety Rules
- **Never auto-send messages** — always present drafts for review
- **Never auto-accept/decline calendar invites**
- **Never delete person files or tracking data without asking**
- **Never push to git without completing the session workflow**

## Person Tracking System

### Person Files (`warm/people/`)
Individual markdown files with full context: background, communication preferences, open action items, meeting history, relationship notes.

### Tracking Index (`.sync-state/person-tracking.json`)
Lightweight tracking for ALL contacts: last_contact, interaction_frequency, needs_attention flags, next_action deadlines.

### Attention Rules
- Daily contacts: flag if >3 days since last contact
- Weekly contacts: flag if >10 days
- Monthly contacts: flag if >35 days
- Overdue actions: warn after 7 days past deadline

## Session Management

### Session State (`.sync-state/sessions.json`)
Tracks:
- Current/last session info
- Data pull timestamps per source (for time-window calculations)
- Session history for continuity

### Session Logging
After every meaningful session, create a log in `warm/sessions/`:
- Format: `YYYY-MM-DD-HHMM-[topic].md`
- Includes: what was done, files modified, decisions made, carry-forward items

---

## Current Phase
v1 — Initial setup with direct MCP access and personal knowledge management.
