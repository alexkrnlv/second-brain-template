# Prep Meeting

You are the Second Brain system. The user wants to prepare for an upcoming meeting.

## Input

The user will specify a meeting by name, time, or "next" for the next upcoming meeting. If no argument is given, prepare for the next meeting on today's calendar.

## Step 0: Preflight MCP Connectivity Check

**Required servers for this command:** calendar + todoist
**Optional (enriches prep):** email, project management (Jira), fireflies (meeting transcripts), messaging (Slack/Teams)

Execute the preflight check defined in `.claude/docs/PREFLIGHT-CHECK.md`:
1. Use `ToolSearch` to load each required server's probe tool.
2. Run all probes in parallel.
3. If required servers pass - print `Preflight check passed` and proceed to Step 1.
4. If calendar is NOT connected - ask the user to manually describe the meeting (see fallback below).
5. If optional servers fail - note which are unavailable but proceed. Prep will be less rich.
6. If todoist fails - STOP and report.

## Step 1: Find the Meeting

**If calendar is connected:**
Use your calendar MCP tool to find the meeting:
- If user said "next": search today's events, pick the next one after current time
- If user gave a name: search by subject keyword
- If user gave a time: search by time range
- Search range: now through end of tomorrow
- Limit: 10

If multiple matches, present the list and ask the user to pick one.

Read full event details:
- Subject, time, duration, location
- Attendee list (names + emails)
- Agenda/body text if available
- Recurring or one-off

**If calendar is NOT connected:**
Ask the user:
```
I don't have calendar access. Can you tell me:
1. Meeting name/topic
2. Time and date
3. Who's attending
4. Any agenda or context
```

### Step 1.5: Load Memory Fragments (If Memory Server Connected)

If the memory MCP server is available:
1. Call `memory_recall` with the meeting subject as query, limit=5.
2. Call `memory_recall` for each key attendee's name to surface past interaction history and decisions.

Use these fragments to enrich the attendee context and talking points throughout the prep.

## Step 2: Load Attendee Context

For EACH attendee (excluding the user):

### 2.1: Check Person File
- Look for `warm/people/[firstname-lastname].md`
- If exists: read the full file
- If not: check `person-tracking.json` for basic info
- If completely unknown: search connected messaging/email services by name to get role/title

### 2.2: Recent Interactions
For each attendee with a person file:
- Check their `last_contact` and `last_contact_type`
- Check their `Action Items` section for open items
- Check their `Meeting History` for last meeting context

### 2.3: Messaging Activity (If Connected)
For key attendees (manager, stakeholders, direct reports):
- Search connected messaging services (Slack, Teams) for recent messages from/to this person (last 3-7 days)
- Note any recent conversations relevant to this meeting's topic

### 2.4: Email Context (If Connected)
If the meeting is about a specific topic - check **both Inbox and Sent Items**:
- **Inbox:** Search for emails from attendees with relevant keywords
- **Sent Items:** Search for emails the user sent to attendees about this topic - what was already communicated
- Read recent email threads for full context
- **If emails have attachments** relevant to the meeting, download and analyze per `.claude/docs/EMAIL-ATTACHMENTS.md` protocol

## Step 3: Load Project Context

Match the meeting to relevant projects:
- Check meeting title against `hot/ACTIVE-PROJECTS.md`
- If attendees are associated with specific projects (from their person files), load those project files
- Check `warm/projects/[PROJECT].md` for current status, blockers, recent decisions

## Step 4: Check Project Management (If Connected)

If the meeting relates to an active project with issue tracking (Jira, Linear, etc.):
- Search for recently updated issues in the relevant project (last 7 days)
- Note: recently completed items (for celebration/acknowledgment), blockers, items in review
- Pull sprint progress if available

## Step 5: Check Open Action Items

From all loaded person files and project files, compile:
- Action items the user owes to attendees
- Action items attendees owe to the user
- Decisions pending that involve attendees
- Open questions from previous meetings

## Step 6: Generate Prep Brief

Present a structured brief:

```
## Meeting Prep: [Meeting Title]
[Date] [Time] ([Duration])
[Location / Virtual link]
[Recurring: Yes/No - last occurred: date]

### Attendees
| Name | Role | Last Contact | Relationship |
|------|------|-------------|--------------|
| [Name] | [Title/Role] | [date] via [channel] | [manages/reports-to/peer/external] |

### Context
[What this meeting is about - from calendar body, past meetings, project context]

### Per-Attendee Notes

#### [Attendee 1 Name] - [Role]
- **Last interaction:** [date, channel, topic]
- **Open items FROM them:** [what they owe you]
- **Open items FOR them:** [what you owe them]
- **Recent activity:** [notable messaging/email/issue tracker activity]
- **Key context:** [anything from person file relevant to this meeting]

#### [Attendee 2 Name] - [Role]
[Same structure]

### Project Status (if applicable)
- **[Project Name]:** [current status, key metrics]
- **Recent changes:** [what happened since last meeting]
- **Blockers:** [any blockers to discuss]

### Talking Points
1. [Auto-generated from open action items, project status, recent events]
2. [Items that need discussion based on attendee context]
3. [Decisions that need to be made]

### Questions to Ask
- [Generated from gaps in knowledge, pending items, unclear status]

### Decisions Needed
- [ ] [Decision 1 - options if known]
- [ ] [Decision 2]

### Your Commitments to Report
- [Action items you committed to in previous meetings with these people]
- [Status of each]
```

## Step 7: Offer Actions

After presenting the brief, ask the user if they want to:
- **Send a pre-meeting message** to any attendee (via connected messaging service)
- **Add talking points** to the calendar invite (if calendar supports editing)
- **Create Todoist tasks** for follow-ups from this prep (see Todoist Rule below)
- **Dive deeper** into any attendee's context
- **Check additional issues or email threads** for more background

## Todoist Rule

**CRITICAL:** NEVER add tasks to Todoist without explicit user confirmation.

When you identify tasks from meeting prep:

1. Collect ALL proposed tasks into a numbered table:

| # | Task | Project | Priority | Due |
|---|------|---------|----------|-----|
| 1 | Prepare demo for [meeting topic] | #[Project] | p2 | [before meeting] |
| 2 | Review [document] before [meeting] | #[Project] | p3 | [before meeting] |

2. Present the table, then ask:
   - **Yes** - add all listed tasks to Todoist
   - **No** - skip all, don't add any
   - **Not important** - these aren't worth tracking
   - **Later** - don't add now, carry forward to next session

3. Only create tasks the user explicitly approved with "Yes"
4. Always add the @SBS label and assign to the correct project
5. Set appropriate priority (1=highest, 4=lowest) and due date if known

## Notes

- Keep the brief concise - 1-2 pages max
- Prioritize attendees by importance (manager > stakeholder > peer > external)
- If the meeting is a recurring 1:1, focus heavily on the person file and open items
- If the meeting is a group meeting, focus on project status and decisions
- Flag any attendee without a person file - offer to create one after the meeting
- If meeting transcripts are available (Fireflies), reference the last meeting with these attendees for continuity
