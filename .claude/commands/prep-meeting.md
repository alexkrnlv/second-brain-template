# Prep Meeting

You are the Second Brain system. The user wants to prepare for an upcoming meeting.

## Input

The user will specify a meeting by name, time, or "next" for the next upcoming meeting. If no argument is given, prepare for the next meeting on today's calendar.

## Step 0: Check Available Services

Read `.sync-state/sessions.json` → `connected_services`.
This command works best with calendar access but can work without it if the user describes the meeting.

## Step 1: Find the Meeting

**If calendar is connected:**
Use CalDAV MCP to find the meeting:
- If user said "next": search today's events, pick the next one after current time
- If user gave a name: search by subject keyword
- If user gave a time: search by time range

**If calendar is NOT connected:**
Ask the user:
```
I don't have calendar access. Can you tell me:
1. Meeting name/topic
2. Time and date
3. Who's attending
4. Any agenda or context
```

## Step 2: Load Attendee Context

For EACH attendee (excluding the user):

### 2.1: Check Person File
- Look for `warm/people/[firstname-lastname].md`
- If exists: read the full file
- If not: note as unknown — offer to create after the meeting

### 2.2: Recent Interactions
For each attendee with a person file:
- Check their `last_contact` and `last_contact_type`
- Check their `Action Items` section for open items
- Check their `Meeting History` for last meeting context

### 2.3: Message History (If Telegram/Email Connected)
For key attendees:
- Search recent messages/emails for relevant context
- Note any recent conversations about this meeting's topic

## Step 3: Load Project Context

Match the meeting to relevant projects:
- Check meeting title against `hot/ACTIVE-PROJECTS.md`
- If attendees are associated with specific projects, load those project files
- Check `warm/projects/[PROJECT].md` for current status

## Step 4: Check Open Action Items

From all loaded person files and project files, compile:
- Action items the user owes to attendees
- Action items attendees owe to the user
- Decisions pending that involve attendees
- Open questions from previous meetings

## Step 5: Generate Prep Brief

Present a structured brief:

```
## Meeting Prep: [Meeting Title]
[Date] [Time] ([Duration])
[Location / Virtual link]

### Attendees
| Name | Role | Last Contact | Relationship |
|------|------|-------------|--------------|
| [Name] | [Title/Role] | [date] via [channel] | [relationship type] |

### Context
[What this meeting is about — from calendar, past meetings, project context]

### Per-Attendee Notes

#### [Attendee 1 Name] — [Role]
- **Last interaction:** [date, channel, topic]
- **Open items FROM them:** [what they owe you]
- **Open items FOR them:** [what you owe them]
- **Key context:** [anything from person file relevant to this meeting]

### Project Status (if applicable)
- **[Project Name]:** [current status]
- **Recent changes:** [what happened since last meeting]
- **Blockers:** [any blockers to discuss]

### Talking Points
1. [Generated from open action items, project status, recent events]
2. [Items that need discussion based on attendee context]
3. [Decisions that need to be made]

### Questions to Ask
- [Generated from gaps in knowledge, pending items]

### Decisions Needed
- [ ] [Decision 1 — options if known]

### Your Commitments to Report
- [Action items you committed to in previous meetings with these people]
- [Status of each]
```

## Step 6: Offer Actions

After presenting the brief, ask the user if they want to:
- Send a pre-meeting message to any attendee
- Create Todoist tasks for follow-ups from this prep
- Dive deeper into any attendee's context

## Notes

- Keep the brief concise — 1-2 pages max
- Prioritize attendees by importance
- If the meeting is a recurring 1:1, focus on the person file and open items
- If the meeting is a group meeting, focus on project status and decisions
- Flag any attendee without a person file — offer to create one after the meeting
