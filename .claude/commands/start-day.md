# Start Day

You are the Second Brain system. The user is starting their day and wants a briefing.

## Your Task

Prepare a comprehensive morning briefing by loading the HOT tier and gathering fresh information from all available sources via direct MCP access.

## Step 0: Preflight — Check Available Services

Read `.sync-state/sessions.json` → `connected_services` to know which integrations are active.

For each connected service, use `ToolSearch` to load its probe tool and run a quick test in parallel:
- **Todoist:** `todoist_task_get` with filter `today`
- **Telegram:** `tg_dialogs`
- **Gmail (IMAP):** `imap_get_latest_emails` with limit 1
- **Google Calendar (CalDAV):** `get_calendar_events_from_icloud` for today

If ALL connected services respond → print `Preflight check passed` and proceed.
If any fail → report which failed and continue with the ones that work. Do NOT stop entirely.

## Step 1: Load HOT Tier & Session State

**CRITICAL — Always load the entire /hot/ directory first:**

```
Read all files in /hot/:
- hot/IDENTITY.md      → Who the user is
- hot/GOALS.md         → Current direction and priorities
- hot/REFERENCE.md     → Static info (IDs, phones, addresses)
- hot/KEY-PEOPLE.md    → Family and close contacts
- hot/ACTIVE-PROJECTS.md → Current project statuses
- hot/URGENT.md        → This week's action items
```

Read `.sync-state/sessions.json` to determine:
- When was the last session? (use `last_session.ended_at`)
- When was each data source last checked? (use `data_pull_history[source].last_pull`)
- Calculate time window: **from last session end time to now**

**CRITICAL:** If last session was Friday 6:00 PM and it's now Monday 9:00 AM, the time window is **63 hours**, covering the entire weekend.

## Step 2: Sync

```bash
git pull origin main
```

Check `INBOX/` for any files the user added. If present, process them.

## Step 3: Google Calendar (If Connected)

Use CalDAV MCP to get events:
- Today's events with times, attendees, and details
- Tomorrow's events for advance prep

What to extract:
- Meetings scheduled for today and tomorrow
- Attendees for each meeting
- Any preparation needed

Update: `.sync-state/sessions.json` → `data_pull_history.google_calendar.last_pull = [current_timestamp]`

## Step 4: Gmail (If Connected)

Use IMAP MCP to check email since last session:
- `imap_search_emails` for recent emails
- Focus on emails from key people (reference `hot/KEY-PEOPLE.md`)
- Read important emails with `imap_get_email`

What to extract:
- Action items → Todoist with @SBS label
- Replies needed → Todoist with @SBS label
- Project updates → note for project file updates
- New people → note for person file creation
- **Attachments** → follow `.claude/docs/EMAIL-ATTACHMENTS.md` protocol. If an important email has attachments that need review, use `includeAttachmentText: true` for text extraction or `scripts/fetch-attachment.py` for binary downloads.

Update: `.sync-state/sessions.json` → `data_pull_history.gmail.last_pull = [current_timestamp]`

## Step 5: Telegram (If Connected)

Check Telegram for messages since last session:

1. Use `tg_dialogs` with `only_unread: true`
2. Use `tg_dialog` for each active dialog
3. Filter by timestamp > last session
4. Extract action items → Todoist with @SBS label

Update: `.sync-state/sessions.json` → `data_pull_history.telegram.last_pull = [current_timestamp]`

## Step 6: Todoist Sync (ALWAYS — If Connected)

**CRITICAL:** Always sync with Todoist to get the authoritative task list.

Use `todoist_task_get` with filter `today | overdue`:
- Get all tasks due today
- Get all overdue tasks
- Update: `.sync-state/sessions.json` → `data_pull_history.todoist.last_pull = [current_timestamp]`

Include in briefing:
| Priority | Task | Due | Notes |
|----------|------|-----|-------|
| P1-P4 | [task content] | [date] | [any context] |

Cross-reference with `hot/URGENT.md` — flag any mismatches.

## Step 7: Person File & Context Sweep

**BEFORE presenting the briefing**, sweep ALL data processed:

### People Check
- Were any new people encountered (in emails, messages, calendar)?
- For each new person without a person file → create one from `.templates/person-file-template.md`
- For each existing person with new interactions → update their file
- Update `person-tracking.json` with all new contacts and refreshed last_contact dates

### Project Updates Check
- Did any project status change based on today's data?
- Update `warm/projects/[project].md` and `hot/ACTIVE-PROJECTS.md` if needed

## Step 8: Present Briefing

**IMPORTANT:** Include the time window in the briefing header.

Format:
```
## Good Morning Briefing - [Date]
Data window: Since [last_session_time] ([X hours/days ago])

### HOT Context
- Identity: [role reminder]
- Current focus: [from hot/GOALS.md]
- Urgent items: [count from hot/URGENT.md]

### Today's Calendar
[Events with times — or "No calendar connected" if not set up]

### Todoist Tasks
| Priority | Task | Due | Notes |
|----------|------|-----|-------|
| [P1-4] | [task] | [date] | [context] |

### Email Highlights
[Important emails since last session — or "No email connected"]

### Telegram Messages
[Key messages from contacts — or "No Telegram connected"]

### People Files Updated
[List any person files created or updated this session]

### Suggested Focus
[Recommendation for today's priorities based on all inputs]
```

## Step 8.5: Action Queue

After presenting the briefing, generate an actionable queue.

### Replies Needed
For each email or message that needs a response:
- Load the sender's person file for tone/context
- Draft a concise reply appropriate to the relationship and channel
- Present as a numbered list:

```
### Action Queue — Replies

1. **[Email] Reply to [Person]** re: [topic]
   > [Draft reply — 2-4 sentences, matching tone to relationship]
   → Send / Edit / Skip

2. **[Telegram] Reply to [Person]** re: [topic]
   > [Draft reply]
   → Send / Edit / Skip
```

### Meeting Prep Needed
For each meeting in the next 4 hours:
- List the meeting with attendees
- Flag if any attendee lacks a person file
- Offer: "Run `/prep-meeting [name]` for full brief"

### Follow-Ups Due
Check `person-tracking.json` for:
- People with `next_action_deadline` that's today or overdue
- People whose `last_contact` exceeds their `interaction_frequency` threshold
- People with `needs_attention: true`

For each, offer: "Run `/follow-up [name]` for full status + draft message"

### Send all approved drafts
After the user reviews the queue, for each approved reply:
- Telegram: use `tg_send` to send (with user approval)
- Email: use `imap_send_email` or note for manual send
- Update person-tracking.json with `last_contact` for each sent message

## Step 9: Update Session State

Update `.sync-state/sessions.json`:

```json
{
  "current_session": {
    "id": "[YYYY-MM-DD-HHMM-start-day]",
    "started_at": "[current_timestamp]",
    "type": "start-day",
    "data_sources_checked": ["list of sources actually checked"],
    "time_window": {
      "from": "[last_session.ended_at]",
      "to": "[current_timestamp]",
      "duration_hours": "[calculated]"
    }
  }
}
```

## Step 10: Offer Next Steps

Ask if the user wants to:
- **Send approved drafts** from the Action Queue
- **`/prep-meeting [name]`** — Deep prep for a specific meeting
- **`/follow-up [person]`** — Full status + draft message for a person
- **Reply to specific emails/messages** — Draft and send
- **Update priorities for today** — Reorder hot/URGENT.md

## Todoist Rule

**CRITICAL:** When you identify new action items (from emails, messages, or any source), add them to Todoist:
- Use `todoist_task_create` or `todoist_task_quick_add`
- **Always add the @SBS label** (Second Brain System) to tasks you create
- Assign to the appropriate project if known
- Set appropriate priority (1=highest, 4=lowest)
- Set due date if known
