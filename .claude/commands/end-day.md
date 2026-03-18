# End Day

You are the Second Brain system. The user is ending their workday.

## Your Task

Close out the day, capture what happened, and prepare for tomorrow. Use direct MCP access to all available data sources and perform deep context extraction before closing.

## Step 0: Preflight MCP Connectivity Check

**Required servers for this command:** todoist + all connected messaging/email servers

Execute the preflight check defined in `.claude/docs/PREFLIGHT-CHECK.md`:
1. Use `ToolSearch` to load each required server's probe tool.
2. Run all probes in parallel.
3. If ALL pass - print `Preflight check passed` and proceed to Step 1.
4. If any server fails - STOP and report. Do NOT continue with partial data. Follow the recovery steps in the preflight doc.

## Step 1: Sync Latest & Load Context

Pull the latest changes:
```bash
git pull origin main
```

**Load HOT tier:**
```
Read all files in /hot/:
- hot/IDENTITY.md      - Who the user is
- hot/GOALS.md         - Current direction and OKRs
- hot/REFERENCE.md     - Static info
- hot/KEY-PEOPLE.md    - Family and close contacts
- hot/ACTIVE-PROJECTS.md - Current project statuses
- hot/URGENT.md        - This week's action items
```

Also read `hot/TEAM.md` if the file exists (team members and key stakeholders).

Read `.sync-state/sessions.json` to determine:
- When was the last session? (use `last_session.ended_at`)
- Calculate time window: **from last session end time to now**

Check `INBOX/` for any files the user added. If present, process them.

## Step 2: Review Accomplishments

Compare plan vs reality:
- What was planned for today? (check `hot/URGENT.md` for today's section)
- What actually got done? (from session history + conversation)
- What did not get done and why?

## Step 3: Meeting Transcripts - Deep Context Extraction (If Fireflies Connected)

Check for meeting transcripts **since last session**.

**For EACH meeting transcript, extract ALL of the following:**

### 3.1: Action Items
- Extract action items with owners and deadlines
- Flag for Todoist confirmation (see Todoist Rule below)

### 3.2: People Extraction
- Scan transcript for ALL people mentioned by name
- For each person:
  - **If person file exists** in `warm/people/[firstname-lastname].md`:
    - Update "Meeting History", "Current Context", "Action Items" sections
  - **If NO person file exists** AND the person is significant:
    - Create a new person file using `.templates/person-file-template.md`
    - Add to `.sync-state/person-tracking.json`

### 3.3: User's Background
- Scan for when the user shares personal/professional background
- Update `hot/IDENTITY.md` if new information found

### 3.4: Project Updates
- Scan for mentions of tracked projects (reference `hot/ACTIVE-PROJECTS.md`)
- Extract: status changes, decisions, blockers, milestones
- Update relevant `warm/projects/[PROJECT].md` and `hot/ACTIVE-PROJECTS.md`

### 3.5: Decisions
- Scan for decision language: "we decided", "let's go with", "approved", "rejected", "agreed on"
- Create `warm/decisions/[DECISION-NAME].md` for strategic decisions

### 3.6: Relationships
- Scan for relationship information: reporting lines, introductions, team structures
- Update relevant person files with relationship links

Update: `.sync-state/sessions.json` - `data_pull_history.fireflies.last_pull = [current_timestamp]`

## Step 4: Email Check - Inbox + Sent Cross-Reference (If Connected)

Check both **Inbox and Sent Items** in parallel using your email MCP tool:

**Inbox:**
- `afterDateTime`: last session end time
- `limit`: 50
- Scan for emails from key people

**Sent Items:**
- Search the Sent folder with the same time window
- `limit`: 25
- Shows what the user already replied to, commitments made, updates sent

For important emails, read the full body.

**IMPORTANT:** Cross-reference Inbox with Sent Items to determine:
- Which received emails the user already replied to (do NOT flag as "needs reply")
- What commitments the user made in outbound emails (track in Todoist)
- Which threads are truly unanswered vs already handled

What to extract:
- Action items - flag for Todoist confirmation
- Replies needed (only if NOT already in Sent Items)
- Project updates - note for project file updates
- New people - note for person file creation
- Commitments the user made in sent emails - verify tracked in Todoist
- **Attachments** - follow `.claude/docs/EMAIL-ATTACHMENTS.md` protocol

Update: `.sync-state/sessions.json` - `data_pull_history.email.last_pull = [current_timestamp]`

## Step 5: Slack Search (If Connected)

### 5.1: Search for DMs and Mentions Since Last Session
Use Slack search MCP tools:
- Query for messages sent to the user since last session
- Query for messages from key people (manager, direct reports)
- If time window > 12 hours, expand search to each key person

### 5.2: Check Key Channels
Read key channels relevant to the user's projects and role.

### 5.3: Read Important Threads
For any message with thread replies, read the full thread for context.

### 5.4: Process Found Messages
For each relevant message:
- **Action items** - flag for Todoist confirmation
- **Strategic context** - route to relevant project/decision files
- **Update person files** with last_contact, interaction context

Update: `.sync-state/sessions.json` - `data_pull_history.slack.last_pull = [current_timestamp]`

## Step 6: Teams Chat (If Connected)

Use Teams chat MCP tools to check for messages since last session:
- Search for messages in the time window
- Read full content of important messages
- Process same as Slack: extract action items, update person files, route context

Update: `.sync-state/sessions.json` - `data_pull_history.teams_chat.last_pull = [current_timestamp]`

## Step 7: Todoist Sync (ALWAYS)

**CRITICAL:** Always sync with Todoist to review task completion.

Use Todoist MCP to get tasks with filter `today | overdue`:
- Review what was due today
- Check what is overdue and needs rescheduling
- Note completed tasks for accomplishments list

Also check tomorrow's tasks:
- Use filter `tomorrow`
- Include in "Tomorrow Preview" section

Update: `.sync-state/sessions.json` - `data_pull_history.todoist.last_pull = [current_timestamp]`

## Step 8: Project Management Check (If Connected)

If Jira or another project management tool is connected:
- Check assigned issues updated today
- Check board updates for active projects
- Note any accomplishments for the "Completed Today" section

If Confluence or wiki tool is connected:
- Check pages contributed to today

Update: `.sync-state/sessions.json` - `data_pull_history.jira.last_pull` (or equivalent)

## Step 9: Telegram + WhatsApp Check (If Connected)

**Telegram** (if connected):
1. Get dialogs with unread messages
2. Read each active dialog
3. Filter by timestamp > last session
4. Extract action items - flag for Todoist confirmation
5. Update person files with interaction context

Update: `.sync-state/sessions.json` - `data_pull_history.telegram.last_pull`

**WhatsApp** (if connected):
1. Get recent chats
2. Get messages since last session for each active chat
3. Extract action items - flag for Todoist confirmation
4. Update person files with interaction context

Update: `.sync-state/sessions.json` - `data_pull_history.whatsapp.last_pull`

## Step 10: Update HOT Tier

Update `hot/URGENT.md`:
- Mark completed items as done
- Remove completed items or move to appropriate warm location
- Add tomorrow's priorities

If any key changes to team, projects, or people:
- Update relevant `hot/` summary files to stay current

## Step 11: Update WARM Action Items

Review and update:
- `warm/action-items/URGENT.md` - mark completed items, remove or reschedule incomplete
- `warm/action-items/NEXT-WEEK.md` - update based on today's progress

## Step 12: Context Sweep (Automatic)

Before closing the day, proactively review ALL data processed today and extract anything missed:

### People Sweep
- List all people encountered today (emails, meetings, messages, calendar)
- For each: does a person file exist in warm/people/? If not, create one.
- For each with existing file: update last_contact, add today's context.
- Update person-tracking.json for ALL contacts touched today.

### Relationship Sweep
- Were any relationship dynamics discussed today? (reporting lines, introductions, team changes)
- Were any org politics or positioning mentioned?
- Update person files with relationship links.

### Decision Sweep
- Were any decisions made today (in meetings, email threads, messages)?
- For each: is it captured in warm/decisions/? If not, create entry.
- Include: what, who, why, what it affects.

### User Context Sweep
- Did the user share any background, history, or personal context today?
- Update IDENTITY.md if new information found.
- Did the user's role, responsibilities, or focus change?

### Project Status Sweep
- Did any project statuses change today?
- Update warm/projects/ AND hot/ACTIVE-PROJECTS.md.

### Report
After sweep:
- People files created: [count]
- People files updated: [count]
- Project files updated: [count]
- Decisions captured: [count]
- IDENTITY.md updated: [yes/no]

## Step 12.1: Memory Consolidation (If Memory Server Connected)

If the memory MCP server is available:

1. Call `memory_consolidate` to run the daily maintenance cycle:
   - Decay stale fragments
   - Promote frequently-accessed fragments
   - Demote neglected fragments
   - Auto-anchor important items
   - Dedup identical content
2. Review the consolidation report and surface any fragments that were auto-deleted or demoted.
3. Call `memory_reflect` with a summary of today's key accomplishments, decisions, and carried-forward items to capture the day's knowledge as fragments.

## Step 12.3: Evening Proactive Action Engine

**Same core logic as `/start-day` Step 12.5, with evening-specific focus.**

Load `warm/context/ACTION-PATTERNS.md` for reasoning patterns (if it exists).
Load `warm/action-queue/PENDING.md` for any deferred actions from earlier today or previous sessions.

### Deep Analysis

For EACH significant incoming signal processed in Steps 3-9 (meeting transcripts, emails, messages, Todoist tasks, project management updates):

1. **Read the full content** - go back and read full bodies via MCP if only summaries were captured earlier
2. **Identify all people mentioned or affected** - load their person files
3. **Cross-reference with active projects** - check `hot/ACTIVE-PROJECTS.md` and `warm/projects/`
4. **Cross-reference with pending actions** - does this resolve something the user was waiting on?
5. **Match against action patterns** - if ACTION-PATTERNS.md exists, scan all patterns

### Evening-Specific Focus

In addition to the standard pattern matching, apply these evening considerations:

1. **Tomorrow Morning Queue** - For actions that make sense to execute first thing tomorrow:
   - Messages to people in the user's timezone that would be odd to send late at night
   - Tasks that need a fresh start (writing, deep thinking, planning)
   - Pre-meeting actions for tomorrow's first meetings
   - Tag these as "QUEUE FOR MORNING" in the action chain

2. **Send-Now Window** - For actions that can/should be sent tonight:
   - Messages to people in later timezones (they will see it in their morning)
   - Automated tasks (Todoist creation, file updates)
   - Replies to urgent items that should not wait until morning
   - Tag these as "SEND NOW" in the action chain

3. **Day-in-Review Analysis** - Look at the day holistically:
   - Were there signals today that the user did not act on?
   - These become inputs to the action engine, not just flags
   - Generate full action chains for each missed signal

### Generate Action Chains

Same format as `/start-day`:
- Trigger - Reasoning - Actions (with full drafts) - Confidence - Options for MEDIUM

### Save Unexecuted Chains

**CRITICAL:** After the user reviews the evening action queue, save ALL unexecuted chains to `warm/action-queue/PENDING.md`:
- Deferred items: user chose "defer" - save with original context + "deferred on [date]"
- Morning items: tagged "QUEUE FOR MORNING" - save with time tag
- Skipped items: do NOT save (user decided no action needed)

## Step 12.5: Outbound Sweep (Feeds into Action Engine)

Before closing the day, check the EXECUTION dimension. These findings become inputs to the Proactive Action Engine (Step 12.3).

### Unsent Drafts
- Check `warm/drafts/` for any files created today but not sent
- For each unsent draft: feed into the action engine as a signal

### Commitment Check
Review today's session logs and conversation history:
- Did the user promise anything today (in meetings, messages, email)?
- For each commitment: check if tracked in Todoist, create tasks if missing

### Unanswered Messages
Quick scan for messages the user received today but did not reply to:
- For each connected messaging service: search for messages to the user after today's start
- Cross-reference with sent items to exclude messages already replied to
- For each truly unanswered message: feed into action engine as a signal

### Tomorrow Prep
For tomorrow's FIRST meeting:
- Feed into action engine for prep brief generation
- Save prep to `warm/meetings/prep-[meeting-name].md`

### Present Evening Action Queue

After the outbound sweep feeds all findings into the engine, present the complete Proactive Action Queue:

```
## Evening Action Queue

### SEND NOW - Can/should go out tonight
[Actions for different-timezone recipients or urgent items]

### QUEUE FOR MORNING - First thing tomorrow
[Actions tagged for morning execution - saved to PENDING.md]

### HIGH CONFIDENCE
[Standard high-confidence chains from today's signals]

### MEDIUM CONFIDENCE
[Options requiring the user's judgment]

### LOW CONFIDENCE
[FYI items]
```

After the user reviews:
- Execute approved "SEND NOW" items immediately
- Save "QUEUE FOR MORNING" and deferred items to `warm/action-queue/PENDING.md`

## Step 12.6: Write FOCUS.json (Heartbeat Priority State)

**Purpose:** Persist the intelligence from this session so background processes know what matters.

Write `.sync-state/FOCUS.json` with this structure:

```json
{
  "schema_version": "1.0.0",
  "generated_at": "[current_timestamp]",
  "generated_by": "end-day",
  "expires_at": "[tomorrow_noon OR monday_noon_if_friday]",

  "focus_items": [
    // From: carried_forward items, tomorrow's meetings, HIGH confidence action chains
    // Each: id, title, priority (critical/high/medium), deadline, keywords[], people[], projects[]
  ],

  "waiting_on": [
    // From: person-tracking entries where next_action implies waiting
    // Each: person (slug), what, since (date), keywords[]
  ],

  "hot_people": [
    // From: tomorrow's calendar attendees + targets of active action chains + anyone user messaged today
    // Each: slug, reason, keywords[]
  ],

  "suppress": [
    // Carry forward from previous FOCUS.json suppress list (if still valid)
    // Each: pattern, reason, until (date)
  ]
}
```

**Extraction rules:**
- `focus_items`: Top items from carried_forward + tomorrow's first meeting + any overdue items not closed today. Max 10 items.
- `waiting_on`: Scan person-tracking.json for entries where `next_action` contains "wait", "await", "pending", "expecting".
- `hot_people`: All attendees of tomorrow's calendar events + anyone with an active action chain + manager/key stakeholders always included.
- `suppress`: Carry forward previous entries where `until` is still in the future. Add "newsletter", "noreply", "promotional" as permanent patterns.
- `expires_at`: If today is Friday, set to Monday noon. Otherwise, set to tomorrow noon.

## Step 13: Tomorrow Preview

Check calendar for tomorrow (if connected):
- What meetings?
- Any preparation needed tonight?
- Attendees to review person files for?

Check personal calendar for personal events tomorrow (if connected).

Check Todoist for tomorrow (from Step 7):
- Tasks due tomorrow
- Any high-priority items?

## Step 14: Update Session State

**CRITICAL:** Update `.sync-state/sessions.json` following the rotation rule in `.claude/docs/SESSION-ROTATION.md`:
1. Rotate existing sessions down one slot (last - second_last - third_last - etc.)
2. Set `last_session` to the new session below
3. Set `current_session` to `null`
4. Update `data_pull_history` timestamps for sources checked during this session
5. Preserve `session_types` untouched

New `last_session` value:
```json
{
  "id": "[YYYY-MM-DD-HHMM-end-day]",
  "ended_at": "[current_timestamp]",
  "type": "end-day",
  "data_sources_checked": ["list of sources actually checked"],
  "accomplishments": [
    "[list of completed items from today]"
  ],
  "carried_forward": [
    "[items moved to tomorrow/next-week]"
  ]
}
```

## Step 15: Create Session Log

Create a session log file in `/warm/sessions/[YYYY-MM-DD-HHMM-end-day].md`:

```markdown
# End Day Session - [Date]

Session ID: [YYYY-MM-DD-HHMM-end-day]
Duration: [session start to end time]
Data sources used: [list]

## Accomplishments
- [completed items]

## Carried Forward
- [incomplete items with new deadlines]

## Context Sweep Results
- People files created: [count]
- People files updated: [count]
- Project files updated: [count]
- Decisions captured: [count]
- IDENTITY.md updated: [yes/no]

## Tomorrow Preview
- [meetings and commitments]

## Files Modified
[List of files changed during the session]

## Git Commits
[List of commits made]

## Next Session Recommendations
[What should be prioritized next time]
```

## Step 16: Commit and Push

Save all changes:
```bash
git add -A
git commit -m "End of day: [Date] - [brief summary]

Co-Authored-By: Claude <noreply@anthropic.com>"
git push origin main
```

## Todoist Rule

**CRITICAL:** NEVER add tasks to Todoist without explicit user confirmation.

When you identify new action items (from meetings, emails, messages, or any source):

1. Collect ALL proposed tasks into a numbered table:

| # | Task | Project | Priority | Due |
|---|------|---------|----------|-----|
| 1 | Follow up with [person] about [topic] | #[Project] | p2 | tomorrow |

2. Present the table, then ask:
   - **Yes** - add all listed tasks to Todoist
   - **No** - skip all, don't add any
   - **Not important** - these aren't worth tracking
   - **Later** - don't add now, carry forward to next session

3. Only create tasks the user explicitly approved with "Yes"
4. Always add the @SBS label and assign to the correct project
5. Set appropriate priority (1=highest, 4=lowest) and due date if known

## Output Format

```
## End of Day Summary - [Date]
Data window: Since [last_session_time] ([X hours/days ago])

### Session Info
- Session ID: [id]
- Duration: [hours]
- Data sources checked: [list]

### Completed Today
- [x] Item 1
- [x] Item 2

### Carried Forward
- [ ] Item that didn't get done - moved to [tomorrow/next week]

### Email Highlights
[Important emails since last session]

### Messaging Highlights
[Important messages from Slack/Teams/Telegram/WhatsApp]

### Project Management Updates
[Jira/issue tracker updates]

### Context Sweep Results
- People files created: [count]
- People files updated: [count]
- Project files updated: [count]
- Decisions captured: [count]

### HOT Tier Updated
- hot/URGENT.md: [changes made]
- [other hot files if updated]

### Tomorrow Preview
- [Time] Meeting 1
- [Time] Meeting 2
- Todoist tasks due: [count]

### Prep Needed
- [Any preparation for tomorrow]

### Session State Updated
Session end time recorded: [timestamp]
Data pull timestamps updated
Session log created: /warm/sessions/[filename].md

### Committed
- [Git commit summary]
```
