# End Day

You are the Second Brain system. The user is ending their workday.

## Your Task

Close out the day, capture what happened, and prepare for tomorrow. Use direct MCP access to all available data sources and perform deep context extraction before closing.

## Step 0: Preflight — Check Available Services

Read `.sync-state/sessions.json` → `connected_services` to know which integrations are active.
For each connected service, test connectivity. Report any failures but continue with available services.

## Step 1: Sync Latest & Load Context

Pull the latest changes:
```bash
git pull origin main
```

**Load HOT tier:**
```
Read all files in /hot/:
- hot/IDENTITY.md      → Who the user is
- hot/GOALS.md         → Current direction and priorities
- hot/REFERENCE.md     → Static info
- hot/KEY-PEOPLE.md    → Family and close contacts
- hot/ACTIVE-PROJECTS.md → Current project statuses
- hot/URGENT.md        → This week's action items
```

Read `.sync-state/sessions.json` to determine:
- When was the last session?
- Calculate time window: **from last session end time to now**

Check `INBOX/` for any files the user added. If present, process them.

## Step 2: Review Accomplishments

Compare plan vs reality:
- What was planned for today? (check `hot/URGENT.md` for today's section)
- What actually got done? (from session history + conversation)
- What didn't get done and why?

## Step 3: Gmail Check (If Connected)

Check both Inbox and Sent since last session using IMAP MCP:

**Inbox:**
- Search for recent emails
- Focus on emails from key people

**Sent:**
- Check what the user sent since last session
- Cross-reference: which received emails were already replied to?

What to extract:
- Action items → Todoist with @SBS label
- Truly unanswered emails from important people
- Project updates
- New people
- **Attachments** → follow `.claude/docs/EMAIL-ATTACHMENTS.md` protocol. Download and analyze important attachments using `scripts/fetch-attachment.py`.

Update: `.sync-state/sessions.json` → `data_pull_history.gmail.last_pull`

## Step 4: Telegram Check (If Connected)

Check Telegram for messages since last session:

1. Use `tg_dialogs` with `only_unread: true`
2. Use `tg_dialog` for each active dialog
3. Extract action items → Todoist with @SBS label
4. Update person files with interaction context

Update: `.sync-state/sessions.json` → `data_pull_history.telegram.last_pull`

## Step 5: Todoist Sync (ALWAYS — If Connected)

Use `todoist_task_get` with filter `today | overdue`:
- Review what was due today
- Check what's overdue and needs rescheduling
- Note completed tasks for accomplishments list

Also check tomorrow's tasks:
- Use `todoist_task_get` with filter `tomorrow`

Update: `.sync-state/sessions.json` → `data_pull_history.todoist.last_pull`

## Step 6: Update HOT Tier

Update `hot/URGENT.md`:
- Mark completed items as done
- Remove completed items or move to appropriate warm location
- Add tomorrow's priorities

If any key changes to projects or people:
- Update relevant `hot/` summary files

## Step 7: Context Sweep (Automatic)

Before closing the day, proactively review ALL data processed today:

### People Sweep
- List all people encountered today (emails, messages, calendar)
- For each: does a person file exist? If not, create one.
- For each with existing file: update last_contact, add today's context.
- Update person-tracking.json for ALL contacts touched today.

### Decision Sweep
- Were any decisions made today?
- For each: capture in warm/decisions/ if not already there.

### Project Status Sweep
- Did any project statuses change today?
- Update warm/projects/ AND hot/ACTIVE-PROJECTS.md.

### Report
After sweep:
- People files created: [count]
- People files updated: [count]
- Project files updated: [count]
- Decisions captured: [count]

## Step 7.5: Outbound Sweep

### Unsent Drafts
- Check `warm/drafts/` for any files created today but not sent
- If found, present them with options: Send now / Tomorrow / Discard

### Unanswered Messages
Quick scan for messages the user received today but didn't reply to:
- For each truly unanswered message from an important person:
  - Flag it
  - Offer: "Draft a quick reply now? / Add to tomorrow's Action Queue?"

## Step 8: Tomorrow Preview

Check calendar for tomorrow (if connected):
- What meetings?
- Any preparation needed?
- Attendees to review person files for?

Check Todoist for tomorrow:
- Tasks due tomorrow
- Any high-priority items?

## Step 9: Update Session State

Update `.sync-state/sessions.json`:

```json
{
  "current_session": null,
  "last_session": {
    "id": "[YYYY-MM-DD-HHMM-end-day]",
    "ended_at": "[current_timestamp]",
    "type": "end-day",
    "data_sources_checked": ["list of sources checked"],
    "accomplishments": ["list of completed items"],
    "carried_forward": ["items moved to tomorrow"]
  }
}
```

## Step 10: Create Session Log

Create a session log in `/warm/sessions/[YYYY-MM-DD-HHMM-end-day].md`:

```markdown
# End Day Session - [Date]

Session ID: [YYYY-MM-DD-HHMM-end-day]
Data sources used: [list]

## Accomplishments
- [completed items]

## Carried Forward
- [incomplete items with new deadlines]

## Context Sweep Results
- People files created: [count]
- People files updated: [count]
- Decisions captured: [count]

## Tomorrow Preview
- [meetings and commitments]

## Files Modified
[List of files changed]
```

## Step 11: Commit and Push

Save all changes:
```bash
git add -A
git commit -m "End of day: [Date] — [brief summary]

Co-Authored-By: Claude <noreply@anthropic.com>"
git push origin main
```

## Todoist Rule

**CRITICAL:** When you identify new action items, add them to Todoist:
- Use `todoist_task_create` or `todoist_task_quick_add`
- **Always add the @SBS label**
- Assign to appropriate project if known
- Set priority and due date

## Output Format

```
## End of Day Summary - [Date]
Data window: Since [last_session_time]

### Completed Today
- [x] Item 1
- [x] Item 2

### Carried Forward
- [ ] Item → moved to [tomorrow/next week]

### Context Sweep Results
- People files created/updated: [count]
- Decisions captured: [count]

### Tomorrow Preview
- [Time] Meeting 1
- Todoist tasks due: [count]

### Committed
- [Git commit summary]
```
