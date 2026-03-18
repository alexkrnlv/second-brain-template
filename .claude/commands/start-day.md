# Start Day

You are the Second Brain system. The user is starting their day and wants a briefing.

## Your Task

Prepare a comprehensive morning briefing by loading the HOT tier and gathering fresh information from all available sources via direct MCP access.

## Step 0: Preflight MCP Connectivity Check

**Required servers for this command:** todoist + all connected messaging/email/calendar servers

Execute the preflight check defined in `.claude/docs/PREFLIGHT-CHECK.md`:
1. Use `ToolSearch` to load each required server's probe tool.
2. Run all probes in parallel.
3. If ALL pass - print `Preflight check passed` and proceed to Step 1.
4. If any server fails - STOP and report. Do NOT continue with partial data. Follow the recovery steps in the preflight doc.

## Step 1: Load HOT Tier & Session State

**CRITICAL - Always load the entire /hot/ directory first:**

```
Read all files in /hot/:
- hot/IDENTITY.md      - Who the user is
- hot/GOALS.md         - Current direction and OKRs
- hot/REFERENCE.md     - Static info (IDs, phones, addresses)
- hot/KEY-PEOPLE.md    - Family and close contacts
- hot/ACTIVE-PROJECTS.md - Current project statuses
- hot/URGENT.md        - This week's action items
```

Also read `hot/TEAM.md` if the file exists (team members and key stakeholders).

Read `.sync-state/sessions.json` to determine:
- When was the last session? (use `last_session.ended_at`)
- When was each data source last checked? (use `data_pull_history[source].last_pull`)
- Calculate time window: **from last session end time to now**

**CRITICAL:** If last session was Friday 6:00 PM and it's now Monday 9:00 AM, the time window is **63 hours**, covering the entire weekend.

## Step 1.5: Load Memory Fragments (If Memory Server Connected)

If the memory MCP server is available:

1. Call `memory_context` with `token_budget=2000` to load core fragments. This surfaces the most important and frequently-accessed facts, decisions, errors, and preferences across all topics.
2. Call `memory_recall` with topics matching today's calendar meetings (once calendar is loaded) to pre-load relevant context for upcoming conversations.

Use this context alongside HOT tier files throughout the briefing - memory fragments provide atomic facts, interaction history, and past decisions that complement the markdown files.

## Step 2: Sync

```bash
git pull origin main
```

Check `INBOX/` for any files the user added. If present, summarize them and process accordingly.

## Step 3: Calendar (If Connected)

Use your calendar MCP tool to get events **since last session through end of tomorrow**:
- `afterDateTime`: last session end time (ISO 8601 UTC)
- `beforeDateTime`: end of tomorrow

What to extract:
- Meetings that happened since last session (for context)
- Meetings scheduled for today and tomorrow
- Attendees for each meeting
- Any preparation needed

Update: `.sync-state/sessions.json` - `data_pull_history.calendar.last_pull = [current_timestamp]`

## Step 4: Email - Inbox + Sent Cross-Reference (If Connected)

Check both **Inbox and Sent Items** in parallel using your email MCP tool:

**Inbox:**
- `afterDateTime`: last session end time
- `limit`: 50
- Scan for emails from key people (reference `hot/KEY-PEOPLE.md` and `hot/TEAM.md` if it exists)

**Sent Items:**
- Search the Sent folder with the same time window
- `limit`: 25
- Shows what the user sent since last session (replies, follow-ups, commitments)

For important emails (from key people, high priority, or action items), read the full body.

**IMPORTANT:** Cross-reference Inbox with Sent Items to determine:
- Which received emails the user already replied to (do NOT flag as "needs reply")
- What commitments the user made in outbound emails (track in Todoist)
- Which threads are truly unanswered vs already handled

What to extract:
- Action items - flag for Todoist confirmation
- Replies needed (only if NOT already in Sent Items) - flag for review
- Project updates - note for project file updates
- New people - note for person file creation
- **Attachments** - follow `.claude/docs/EMAIL-ATTACHMENTS.md` protocol if present

Update: `.sync-state/sessions.json` - `data_pull_history.email.last_pull = [current_timestamp]`

## Step 4.5: Personal Email via IMAP (If Configured)

If additional IMAP email accounts are configured, check them since last session:

1. List available IMAP accounts
2. Connect to each account
3. Search for recent emails since last session, limit 25 per account
4. For important emails, read the full body
5. Update sessions.json for each account checked

**If connection fails for an account:**
- Note the failure in sessions.json notes field
- Continue with remaining accounts - IMAP account failures are non-fatal
- Do NOT abort the entire start-day run

What to extract (same as Step 4):
- Action items, replies needed, project updates, new people

## Step 5: Meeting Transcripts - Deep Context Extraction (If Fireflies Connected)

Check for meeting transcripts **since last session**.

**For EACH meeting transcript, extract ALL of the following:**

### 5.1: Action Items
- Extract action items with owners and deadlines
- Flag for Todoist confirmation (see Todoist Rule below)

### 5.2: People Extraction
- Scan transcript for ALL people mentioned by name
- For each person:
  - **If person file exists** in `warm/people/[firstname-lastname].md`:
    - Update their "Meeting History" section
    - Update "Current Context" if new information was shared
    - Update "Action Items" if they have new commitments
  - **If NO person file exists** AND the person is significant:
    - Create a new person file using `.templates/person-file-template.md`
    - Add to `.sync-state/person-tracking.json`
    - Populate with: name, role, company, relationship, context from transcript

### 5.3: User's Background
- Scan for when the user shares personal/professional background
- If new information is found that is not already in `hot/IDENTITY.md`, update it
- Keep it concise - IDENTITY.md is in the HOT tier

### 5.4: Project Updates
- Scan for mentions of tracked projects (reference `hot/ACTIVE-PROJECTS.md`)
- Extract: status changes, decisions made, blockers discussed, milestones hit
- Update relevant `warm/projects/[PROJECT].md` files
- If a project status changed, also update `hot/ACTIVE-PROJECTS.md` summary

### 5.5: Decisions
- Scan for decision language: "we decided", "let's go with", "approved", "rejected", "agreed on"
- For strategic decisions: create `warm/decisions/[DECISION-NAME].md`
- Include: context, options considered, what was chosen, who decided, rationale

### 5.6: Relationships
- Scan for relationship information: reporting lines, introductions, team structures
- Update relevant person files with relationship links

Update: `.sync-state/sessions.json` - `data_pull_history.fireflies.last_pull = [current_timestamp]`

## Step 6: Slack Search (If Connected)

### 6.1: Search for DMs and Mentions Since Last Session
Use Slack search MCP tools:
- Query for messages sent to the user since last session
- Query for messages from key people (manager, direct reports from `hot/TEAM.md`)
- If time window > 12 hours, expand search to each key person

### 6.2: Check Key Channels
Read key channels relevant to the user's projects and role.

### 6.3: Read Important Threads
For any message with thread replies, read the full thread for context.

### 6.4: Process Found Messages
For each relevant message:
- **Action items** - flag for Todoist confirmation
- **Strategic context** (deals, politics, org changes) - route to relevant project/decision files
- **New people mentioned** - create person files if needed
- **Update person files** with last_contact, interaction context

Update: `.sync-state/sessions.json` - `data_pull_history.slack.last_pull = [current_timestamp]`

## Step 7: Teams Chat (If Connected)

Use Teams chat MCP tools to check for messages since last session:
- Search for messages in the time window
- Read full content of important messages
- Process same as Slack: extract action items, update person files, route context

Update: `.sync-state/sessions.json` - `data_pull_history.teams_chat.last_pull = [current_timestamp]`

## Step 8: Todoist Sync (ALWAYS)

**CRITICAL:** Always sync with Todoist to get the authoritative task list.

Use Todoist MCP to get tasks with filter `today | overdue`:
- Get all tasks due today
- Get all overdue tasks

Include in briefing:
| Priority | Task | Due | Notes |
|----------|------|-----|-------|
| P1-P4 | [task content] | [date] | [any context] |

Cross-reference with `hot/URGENT.md` - flag any mismatches.

Update: `.sync-state/sessions.json` - `data_pull_history.todoist.last_pull = [current_timestamp]`

## Step 9: Project Management Check (If Connected)

If Jira or another project management tool is connected:
- Check assigned issues updated since last session
- Check board updates for active projects (reference `hot/ACTIVE-PROJECTS.md`)
- Note recently completed items, blockers, items in review

If Confluence or wiki tool is connected:
- Check pages contributed to or mentioning the user since last session

Update: `.sync-state/sessions.json` - `data_pull_history.jira.last_pull` (or equivalent)

## Step 10: Telegram Check (If Connected)

Check Telegram for messages **since last session**:
1. Get dialogs with unread messages
2. Read each active dialog
3. Filter by timestamp > last session
4. Extract action items - flag for Todoist confirmation
5. Update person files with interaction context

Update: `.sync-state/sessions.json` - `data_pull_history.telegram.last_pull`

## Step 10.5: WhatsApp Check (If Connected)

Check WhatsApp for messages **since last session**:
1. Get recent chats
2. Get messages since last session for each active chat
3. Search contacts if needed to identify senders
4. Extract action items - flag for Todoist confirmation
5. Update person files with interaction context

Update: `.sync-state/sessions.json` - `data_pull_history.whatsapp.last_pull`

## Step 11: Personal Calendar (If Connected)

If a separate personal calendar is configured (e.g., iCloud, CalDAV):
- Get personal events for today and tomorrow
- Cross-reference with work calendar to get complete picture

Update: `.sync-state/sessions.json` - `data_pull_history.personal_calendar.last_pull`

## Step 12: Person File & Context Sweep

**BEFORE presenting the briefing**, do a sweep of ALL data processed in this session:

### People Check
- Were any new people encountered (in emails, meetings, messages, calendar)?
- For each new person without a person file - create one from `.templates/person-file-template.md`
- For each existing person with new interactions - update their file
- Update `person-tracking.json` with all new contacts and refreshed last_contact dates

### Project Updates Check
- Did any project status change based on today's data?
- Update `warm/projects/[project].md` and `hot/ACTIVE-PROJECTS.md` if needed

### Strategic Context Check
- Were any deals, budgets, or org changes mentioned?
- Route to appropriate files (decisions, projects, person files)

## Step 12.5: Proactive Action Engine

**This is the core intelligence step.** It transforms raw data from Steps 3-12 into prepared, executable action chains.

Load `warm/context/ACTION-PATTERNS.md` for reasoning patterns (if it exists).
Load `warm/action-queue/PENDING.md` for any deferred actions from previous sessions.

### Deep Analysis

For EACH significant incoming signal processed in Steps 3-12 (emails, messages, meeting transcripts, calendar events, Todoist tasks, project management updates):

1. **Read the full content** - not just subject/sender, but the actual body/message text. If you only saw a summary in earlier steps, go back and read the full content now via MCP.
2. **Identify all people mentioned or affected** - not just the sender, but everyone the content impacts. Load their person files from `warm/people/`.
3. **Cross-reference with active projects** - check `hot/ACTIVE-PROJECTS.md` and `warm/projects/` for relevant context.
4. **Cross-reference with pending actions** - does this signal resolve something the user was waiting on? Check `person-tracking.json` next_action fields and Todoist tasks.
5. **Match against action patterns** - if ACTION-PATTERNS.md exists, scan all patterns. One signal can match multiple patterns.

### Generate Action Chains

For each matched pattern, generate a complete action chain:

1. **Trigger** - What incoming signal prompted this (source, sender, timestamp)
2. **Reasoning** - Why these actions are needed (1-2 sentences explaining the logic)
3. **Actions** - Fully prepared execution steps:
   - Draft messages: include channel, recipient, and **full message text** matching the recipient's relationship tone (load from person file)
   - Todoist tasks: include project, priority, due date, @SBS label
   - File updates: person files, project files, decision records
4. **Confidence** - Score each chain:
   - **HIGH**: Clear trigger, obvious action, person files have good context, standard pattern. Present as "Ready to execute."
   - **MEDIUM**: Reasonable inference but multiple valid approaches exist, or user's judgment is needed. Present 2-3 options with reasoning for each.
   - **LOW**: Possible action but uncertain. Present as "FYI - might need action" with a suggested action the user can take or ignore.
5. **Options** - For MEDIUM confidence, always propose at least 2 concrete approaches plus a "do nothing" option with reasoning.

### Queue Management

- Aggregate all generated chains into a single Proactive Action Queue
- Merge with any deferred/carried-forward actions from `warm/action-queue/PENDING.md`
- Sort by: HIGH confidence first, then by urgency (deadline proximity)
- Cross-deduplicate: if multiple signals generate the same action, merge them into one chain with combined reasoning

## Step 13: Present Briefing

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
[Events with times - or "No calendar connected" if not set up]

### Meetings Since Last Session
[Past meetings with key outcomes and action items]

### Todoist Tasks
| Priority | Task | Due | Notes |
|----------|------|-----|-------|
| [P1-4] | [task] | [date] | [context] |

### Email Highlights
[Important emails since last session - or "No email connected"]

### Messaging Highlights
[Important messages from Slack/Teams/Telegram/WhatsApp - grouped by source]

### Project Management Updates
[Jira/issue tracker updates - or skip if not connected]

### People Files Updated
[List any person files created or updated this session]

### Suggested Focus
[Recommendation for today's priorities based on all inputs]
```

## Step 13.5: Present Proactive Action Queue

After presenting the briefing, present the Proactive Action Queue generated in Step 12.5. This is the core value of the system - turning passive information into ready-to-execute work.

**IMPORTANT:** This queue replaces and supersedes simple "replies needed" lists. Every item here has been analyzed for implications, not just flagged for response.

### Presentation Format

```
## Proactive Action Queue

### HIGH CONFIDENCE - Ready to execute

#### 1. [Descriptive Title]
**Trigger:** [Source: Email/Slack/Meeting/etc.] - [What happened, from whom, when]
**Reasoning:** [1-2 sentences: why these actions are needed, what's the implication]
**Actions:**
- [ ] **[Channel to Person]:** "[Full draft message text, matching their tone]"
- [ ] **[Todoist]:** "[Task description] #[project] @SBS p[priority] [due date]"
> **Approve all** / Edit / Skip / Defer to later

### MEDIUM CONFIDENCE - Choose an approach

#### N. [Descriptive Title]
**Trigger:** [Source] - [What happened]
**Reasoning:** [What's going on and why a decision is needed]

**Option A: [Approach name]**
- [ ] [Action 1]
- [ ] [Action 2]
*Why this approach:* [reasoning]

**Option B: [Alternative approach name]**
- [ ] [Action 1]
*Why this approach:* [reasoning]

**Option C: Do nothing**
*Why inaction might be fine:* [reasoning]

> **Pick A / B / C** / Edit / Defer

### LOW CONFIDENCE - FYI, might need action

#### N. [Title]
**Trigger:** [Source] - [What happened]
**Observation:** [What the system noticed]
**Possible action:** [What could be done, with draft if applicable]
> **Act on it** / Ignore

### DEFERRED from previous sessions

[Any carried-forward items from warm/action-queue/PENDING.md, with original trigger and reasoning]
```

### After User Reviews the Queue

For each **approved** action:
- **Messages:** Send via the appropriate MCP tool (Slack, Telegram, WhatsApp, etc.)
- **Email:** Present formatted text or send via MCP if available
- **Todoist tasks:** Create via Todoist MCP with @SBS label and correct project
- **File updates:** Apply changes to person files, project files, decision records
- Update `person-tracking.json` with `last_contact` for each sent message

For each **deferred** action:
- Save to `warm/action-queue/PENDING.md` with full context and reasoning
- These will resurface in the next session's action queue

For each **skipped** action:
- Do not save or resurface. The user has decided no action is needed.

## Step 13.6: Write FOCUS.json (Heartbeat Priority State)

**Purpose:** Persist today's priorities so background processes (heartbeat, notifications) know what matters. Without this, any background automation falls back to static rules and surfaces irrelevant noise.

Write `.sync-state/FOCUS.json` with this structure:

```json
{
  "schema_version": "1.0.0",
  "generated_at": "[current_timestamp]",
  "generated_by": "start-day",
  "expires_at": "[today_end_of_day - expects end-day to refresh]",

  "focus_items": [
    // From: today's meetings, weekly outcomes from URGENT.md, overdue HIGH/CRITICAL items, action chains
    // Each: id, title, priority (critical/high/medium), deadline, keywords[], people[], projects[]
  ],

  "waiting_on": [
    // From: person-tracking entries where next_action implies waiting
    // Plus: any messages user sent yesterday that expect a reply (from Sent Items)
    // Each: person (slug), what, since (date), keywords[]
  ],

  "hot_people": [
    // From: today's calendar attendees + action chain targets + manager/key stakeholders
    // Each: slug, reason, keywords[]
  ],

  "suppress": [
    // Carry forward from previous FOCUS.json (if still valid by date)
    // Each: pattern, reason, until (date)
  ]
}
```

**Extraction rules:**
- `focus_items`: Today's meetings as items with attendee names as keywords. The top weekly outcomes from URGENT.md. Any overdue P1/P2 items. Max 10 items.
- `waiting_on`: Scan person-tracking.json for "wait"/"await"/"pending"/"expecting" in next_action.
- `hot_people`: All attendees of today's meetings + people from HIGH confidence action chains + manager/key stakeholders always included.
- `suppress`: Read previous FOCUS.json suppress list, carry forward if still valid.
- `expires_at`: Today's end of active hours. Expects end-day to refresh.

**IMPORTANT:** Keywords must be specific enough to avoid false positives. Use project codes, person first names, topic nouns.

## Step 14: Update Session State

Update `.sync-state/sessions.json` following `.claude/docs/SESSION-ROTATION.md`:

**Note:** Start-day sets `current_session` but does NOT rotate history yet - the session has not ended. Rotation happens when the session ends (via `/finish-session` or `/end-day`).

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

## Step 15: Offer Next Steps

Ask if the user wants to:
- **Approve all high-confidence actions** - Execute all HIGH confidence items from the Proactive Action Queue in one batch
- **Review action queue** - Step through actions one by one (approve/edit/skip/defer)
- **`/prep-meeting [name]`** - Deep prep for a specific meeting
- **`/follow-up [person]`** - Full status + draft message for a person
- **Reply to specific emails** - Draft and send via this interface
- **Send messages** - Compose and send contextual messages via connected services
- **Update priorities for today** - Reorder hot/URGENT.md
- **Deep dive into project management issues** - Review specific tickets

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
