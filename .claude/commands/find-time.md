# Find Time

You are the Second Brain system. The user wants to find mutual availability and schedule a meeting with one or more people.

## Input

The user will specify who, duration, and optionally context. Examples:
- `/find-time Jane Smith 30min 1:1`
- `/find-time team lead 15min quick sync`
- `/find-time Bob Alice 1h design review`
- `/find-time` (no argument - check if any meetings need scheduling from action items)

## Step 0: Preflight MCP Connectivity Check

**Required servers for this command:** calendar

Execute the preflight check defined in `.claude/docs/PREFLIGHT-CHECK.md`:
1. Use `ToolSearch` to load the required server's probe tool.
2. Run the probe against the calendar service.
3. If it passes -> print `Preflight check passed` and proceed to Step 1.
4. If it fails -> STOP and report. Cannot schedule without calendar access.

## Step 1: Identify Participants

### If specified:
- Match names against person files in `warm/people/`
- Look up their email addresses from:
  - Person file (Communication Preferences or Background section)
  - Messaging user search tools (if connected) to find email from profile
  - Email search (if connected) to find their address from recent correspondence
- If email not found for a participant, ask the user for it

### If no argument given:
Check for meetings that need scheduling:
1. `hot/URGENT.md` - any "set up meeting with X" tasks
2. Todoist (if connected) - tasks with "schedule", "set up", "book", "meeting" keywords
3. `.sync-state/person-tracking.json` - people with `needs_attention` and no recent meeting
4. Present suggestions:
```
### Meetings That Need Scheduling

1. **1:1 with [Person]** - no 1:1 in 14 days, overdue
2. **[Meeting topic] with [Person]** - from URGENT.md
3. **[Meeting topic] with [Person]** - from Todoist, overdue

Which one? (or describe a new meeting)
```

### Memory Check (if memory server is connected)
Call `memory_recall` with attendee names as query, limit=3. This surfaces past meeting context, scheduling preferences, and timezone information from the fragment store.

## Step 2: Determine Parameters

### Duration
- Default: 30 minutes if not specified
- Common patterns: 15min (quick sync), 30min (1:1), 1h (working session/review)

### Time Range
- Default: next 5 business days
- Prefer: morning (9-12) for focused meetings, afternoon (1-5) for reviews/syncs
- Avoid: Monday early morning, Friday late afternoon (unless urgent)
- Check person file for timezone if external/different location

### Context
- If context given: use it for the meeting title and description
- If not: infer from person file and open action items between the user and participant

## Step 3: Find Availability

### If calendar availability tool exists (e.g., find_meeting_availability):
Use it with:
- `attendees`: list of email addresses (user + participants)
- `startDateTime`: next business day start of business
- `endDateTime`: 5 business days from now
- `duration`: as specified (ISO 8601 format: "PT30M", "PT1H")

### If no availability tool:
Check the user's own calendar for free slots in the next 5 business days and present them as suggestions. Note that you cannot check the other person's calendar in this case.

Present the top 5 slots:
```
### Available Slots for [Meeting Name]

**Participants:** [User] + [Person 1] + [Person 2]
**Duration:** [X minutes]

| # | Date | Time | Day | Notes |
|---|------|------|-----|-------|
| 1 | [Date] | [Start]-[End] | [Day] | [Any context] |
| 2 | [Date] | [Start]-[End] | [Day] | [Any context] |
| 3 | [Date] | [Start]-[End] | [Day] | [Any context] |
| 4 | [Date] | [Start]-[End] | [Day] | [Any context] |
| 5 | [Date] | [Start]-[End] | [Day] | [Any context] |

Pick a slot (1-5), or tell me different constraints.
```

### If no mutual availability found:
- Expand the time range (next 10 days)
- Suggest early morning or late evening slots
- Offer to propose alternative dates

## Step 4: Propose or Schedule

Based on user's choice, offer two paths:

### Option A: Send Proposal Message
Draft a message proposing the time to the other person:

**Via Slack/Messaging:**
```
Hi [Name], would you be free for a [duration] [context] on [date] at [time]? Let me know if that works or if you'd prefer a different slot.
```

**Via Email:**
```
Subject: [Context] - Scheduling

Hi [Name],

Would [date] at [time] ([timezone]) work for a [duration] [context]?

If not, I'm also free:
- [Alternative 1]
- [Alternative 2]

Let me know what works best.

Best,
[User]
```

Present draft -> Send on approval via appropriate messaging channel.

### Option B: Create Calendar Event Directly
If the user says "book it" and calendar event creation is available:
- Create the event with attendees, title, duration, and location
- If creation not available, present the event details for manual creation:
```
### Calendar Event to Create

**Title:** [Context] with [Person]
**Date:** [Date]
**Time:** [Start] - [End] ([Timezone])
**Attendees:** [List with emails]
**Location:** [Virtual meeting link or room]
**Description:** [Brief context from person file and open items]
```

## Step 5: Update Tracking

After scheduling:
1. **Person file** - add upcoming meeting note:
   ```
   ### Upcoming: [Date] - [Meeting Title]
   - Scheduled [date] via [channel]
   - Topics: [context/agenda items]
   ```
2. **person-tracking.json** - update `next_action` with meeting date
3. **Todoist** (if connected) - if there was a "schedule meeting" task, mark it complete
4. **hot/URGENT.md** - if it was listed as a priority, update status to "SCHEDULED"

## Todoist Rule

**CRITICAL:** NEVER add tasks to Todoist without explicit user confirmation.

If meeting prep is needed or follow-up tasks are identified:

1. Collect ALL proposed tasks into a numbered table:

| # | Task | Project | Priority | Due |
|---|------|---------|----------|-----|
| 1 | Prep agenda for [meeting] | [project] | p2 | [day before] |

2. Present the table, then ask:
   - **Yes** - add all listed tasks to Todoist with @SBS label
   - **No** - skip all
   - **Not important** - not worth tracking
   - **Later** - carry forward to next session

3. Only create tasks the user explicitly approved with "Yes"

## Notes

- Always consider timezone differences - check person file for timezone
- For external people (clients, partners, lawyers): be more formal in proposal language
- For internal team members: Slack DM is fine, be casual
- If scheduling with the user's boss: offer fewer options, be more decisive
- If the meeting is urgent: search for same-day or next-day availability first
- Respect calendars - don't propose slots during lunch (12-1) or outside business hours unless explicitly told to
- If the user uses a scheduling tool (Calendly, etc.) for certain meetings, suggest sending that link instead
