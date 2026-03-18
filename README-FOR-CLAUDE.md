# Second Brain - Personal Knowledge & Automation System

This is a persistent knowledge repository AND automation tool. It stores permanent knowledge, manages relationships, and **executes workflows** - drafting replies, prepping meetings, following up with people, and running daily operations.

## Core Principles
- **Knowledge + Execution** - not just storage, but actively doing work on the user's behalf
- The user never needs to think about file organization - the system handles everything
- All interactions are natural conversation
- Context compounds over time
- **Draft, don't auto-send** - all outbound messages require the user's approval

## Three-Tier Knowledge Architecture

### HOT Tier (`/hot/`) - Always Loaded
**Budget: <25KB total.** Loaded at the start of every session.

| File | Purpose |
|------|---------|
| `IDENTITY.md` | Who the user is - role, background, company |
| `GOALS.md` | Current direction, quarterly priorities |
| `REFERENCE.md` | Static info - IDs, addresses, phone numbers |
| `TEAM.md` | Direct reports + key stakeholders |
| `KEY-PEOPLE.md` | Family and close personal contacts |
| `ACTIVE-PROJECTS.md` | Current project statuses and milestones |
| `URGENT.md` | This week's priorities and daily tasks |

### WARM Tier (`/warm/`) - On-Demand
**Budget: <600KB total.** Loaded as needed during sessions.

| Folder | Purpose |
|--------|---------|
| `people/` | Individual person files - relationship management |
| `projects/` | Active project details, logs, context |
| `decisions/` | Decision records with reasoning |
| `meetings/` | Meeting notes and prep materials |
| `sessions/` | Session logs for continuity |
| `action-items/` | URGENT.md and NEXT-WEEK.md (detailed view) |
| `action-queue/` | Proactive Action Engine - pending action chains awaiting review |
| `content/` | Social media drafts and content |
| `personal/` | Private life matters |
| `context/` | Contextual notes (direction, tools, focus) |
| `drafts/` | Queued draft messages awaiting review/send |

### COLD Tier (`/cold/`) - Archive
Archived content older than 6 weeks. Indexed in `cold/INDEX.md`.

## Data Sources (Direct MCP Access)

All data sources are queried directly via MCP. The system adapts to whatever services the user has connected. Common sources:

| Source Category | Examples | Used For |
|----------------|----------|----------|
| **Work Email** | Office365, Gmail (IMAP) | Email search, read, reply |
| **Calendar** | Office365, iCloud, Google | Events, availability, scheduling |
| **Messaging** | Slack, Telegram, WhatsApp | Messages, DMs, channel monitoring |
| **Tasks** | Todoist | Source of truth for action items |
| **Project Management** | Jira, Confluence | Issues, wiki, sprint tracking |
| **Meeting Transcripts** | Fireflies | Transcript extraction, action items |
| **Memory** | Fragment Memory Store (optional) | Structured long-term memory |

> **Note:** Not all sources need to be connected. Skills adapt to available services. At minimum, a task manager (Todoist) provides the best experience.

### Fragment Memory Store (Optional)

SQLite + FTS5 database with 10 MCP tools for structured, searchable long-term memory. Complements the file-based tiers with atomic facts, decisions, errors, preferences, procedures, and relations.

| Tool | Purpose |
|------|---------|
| `memory_context` | Load core fragments at session start (by utility score within token budget) |
| `memory_remember` | Store a new fragment (auto-dedup by content hash) |
| `memory_recall` | Search fragments via FTS5 + structured fallback |
| `memory_reflect` | Extract and store fragments from a session summary |
| `memory_forget` | Delete a fragment by ID |
| `memory_amend` | Update a fragment (preserves history via superseded_by) |
| `memory_link` | Create relationships between fragments |
| `memory_stats` | Memory store statistics |
| `memory_consolidate` | Maintenance: decay, tier transitions, dedup, staleness |
| `memory_rebuild_fts` | Rebuild FTS5 index if search is broken |

**Fragment types:** fact (0.5), decision (0.7), error (0.8), preference (0.9), procedure (0.6), relation (0.5). Errors and preferences never decay.

**Location:** `tools/memory-server/` (db.py, server.py, schema.sql). Database at `tools/memory-server/memory.db` (gitignored).

### Email Attachments
When emails have attachments, use `scripts/fetch-attachment.py` to download them to `INBOX/`. See `.claude/docs/EMAIL-ATTACHMENTS.md` for the full protocol. Text extraction via IMAP `includeAttachmentText: true` is the fast path; binary download is for images, spreadsheets, and complex PDFs.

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
| `/draft-reply [context]` | Reply to email/Slack | Find message, load person context, draft contextual reply |
| `/review-actions` | Review pending proactive actions | Present action queue, process approvals, execute or defer |
| `/send-update [who] [topic]` | Proactive communication | Compose status update with project data |
| `/check-in [person]` | Before 1:1s | Workload, open items, activity, 1:1 agenda |
| `/weekly-report [audience]` | End of week | Auto-generate stakeholder report |
| `/find-time [person] [duration]` | Schedule a meeting | Find mutual availability, propose or book |
| `/daily-post` | Content creation | Generate social media posts from meeting transcripts + context |

### Maintenance
| Skill | When to Use | What It Does |
|-------|-------------|--------------|
| `/plan-week` | Sunday/Monday | Weekly planning, archival, brain health |
| `/organize-brain` | Weekly or as needed | Validate, clean, detect duplicates/conflicts |
| `/process-inbox` | When INBOX has files | Process file drops into knowledge |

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

When processing ANY data source (meetings, emails, Slack, etc.), always extract:
1. **People** - new names -> create person file, existing -> update last_contact
2. **Decisions** - "we decided", "approved", "let's go with" -> decision record
3. **Relationships** - "reports to", "works with", "introduced by" -> person files
4. **User's background** - career history, skills, projects -> IDENTITY.md
5. **Project context** - status changes, blockers, milestones -> project files
6. **Action items** - tasks, commitments, deadlines -> Todoist + action-items

### Todoist Sync (CRITICAL)

**Todoist is the source of truth for action items.** All todos must be mirrored:
- When you extract action items -> add to Todoist with @SBS label (with user confirmation)
- When syncing completed items -> check Todoist for what's done
- If the user marks a task done in Todoist, always record it as done - no second-guessing
- Markdown files in `warm/action-items/` are the backup/detailed view

**NEVER auto-create Todoist tasks.** Present proposed tasks in a numbered table, then ask:
1. Yes - create it
2. No - skip it
3. Not important - skip and note
4. Later - defer

Only create after explicit "Yes".

## Execution Philosophy

This system is a **cowork agent**, not just a filing cabinet. When the user needs something done:

1. **Draft communications** - Never send blindly. Draft -> Present -> User approves -> Send
2. **Prep for meetings** - Load context, generate talking points, identify open items
3. **Follow up with people** - Check status, draft contextual follow-up, send on approval
4. **Track commitments** - What the user promised, what others owe them, deadlines approaching
5. **Cross-reference sources** - Connect Slack threads to email chains to meeting discussions

### Safety Rules
- **Never auto-send messages** - always present drafts for review
- **Never auto-accept/decline calendar invites**
- **Never auto-assign project management tickets** - present recommendations
- **Never delete person files or tracking data without asking**
- **Never push to git without completing the session workflow**

## Proactive Action Engine

The system doesn't just extract information - it reasons about implications and prepares full execution paths.

### How It Works
1. Every incoming signal (email, Slack, meeting, task, message, ticket, inbox file) is analyzed for implications
2. The system matches signals against action patterns (approval cascades, commitment follow-through, information routing, deadline pressure, silence detection, etc.)
3. For each match, it generates a complete **action chain** with drafted messages, Todoist tasks, and file updates
4. Actions are scored by confidence (HIGH/MEDIUM/LOW)
5. Everything is presented for the user's approval - never auto-executed
6. Unexecuted chains persist in `warm/action-queue/PENDING.md` across sessions

### Confidence Levels
- **HIGH**: Clear trigger, obvious action, good context available. Present as "Ready to execute" with one-click approve.
- **MEDIUM**: Reasonable inference but multiple valid approaches. Present 2-3 options with reasoning.
- **LOW**: Possible action but uncertain. Present as "FYI - might need action" with a suggested action.

### When It Runs
- `/plan-week` - Full-week holistic analysis -> action chains mapped to specific days
- `/start-day` - Full analysis of all overnight signals -> morning Proactive Action Queue
- `/end-day` - Evening analysis with send-now vs queue-for-morning logic
- `/process-inbox` - Implication analysis after filing each inbox item
- `/review-actions` - Standalone command to review and execute pending actions mid-day

### Persistence
- Deferred/unexecuted actions persist in `warm/action-queue/PENDING.md`
- Session logs track action chain statistics (generated, approved, deferred, skipped)
- Skipped actions are not resurfaced

## Proactive Layer (Optional, Autonomous)

A lightweight heartbeat daemon (`tools/proactive/heartbeat.py`) that runs every 5 minutes via LaunchAgent, monitoring communication channels for new events.

**Architecture:** Heartbeat checks all channels in parallel (30s timeout each) -> Events triaged by priority -> NOTIFY sends Telegram alert -> ESCALATE invokes Claude to draft contextual reply -> Draft sent via Telegram with Send/Edit/Skip buttons.

**Channels:** Slack (DMs + mentions), Jira (comments, assignments), Email (IMAP), WhatsApp (saved contacts), Todoist (overdue + due soon), Calendar (15-min lookahead).

**Config:** `PROACTIVE.md` (contact priorities, active hours, ignore rules).
**State:** `tools/proactive/state.json` (last_seen per checker, pending approvals, processed events).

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
- Current/last session info (7-slot rotation history)
- Data pull timestamps per source (for time-window calculations)
- Session history for continuity

See `.claude/docs/SESSION-ROTATION.md` for the rotation procedure.

### Session Logging
After every meaningful session, create a log in `warm/sessions/`:
- Format: `YYYY-MM-DD-HHMM-[topic].md`
- Includes: what was done, files modified, decisions made, carry-forward items

### FOCUS.json (`.sync-state/FOCUS.json`)
Priority state file generated by `/start-day`, `/end-day`, and `/plan-week`. Contains:
- Focus items with priorities, deadlines, and keywords
- Waiting-on items (what the user is waiting for from others)
- Hot people (who needs attention today)
- Suppress rules (what to ignore temporarily)

Used by the optional proactive heartbeat daemon for intelligent event scoring.

---

## Current Phase
v2 template - based on main system v5. Executive assistant with structured long-term memory (optional), proactive action engine, autonomous event monitoring (optional), and 15 skill commands.
