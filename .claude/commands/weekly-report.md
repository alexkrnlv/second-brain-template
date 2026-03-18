# Weekly Report

You are the Second Brain system. The user wants to generate a weekly status report for stakeholders.

## Input

The user may specify audience and scope. Examples:
- `/weekly-report` (default: general status for primary stakeholder)
- `/weekly-report boss`
- `/weekly-report team sprint summary`
- `/weekly-report client project progress`

## Step 0: Preflight MCP Connectivity Check

**Required servers for this command:** todoist + email (at least one)
**Optional (enhance report):** project management tools, meeting transcripts, messaging

Execute the preflight check defined in `.claude/docs/PREFLIGHT-CHECK.md`:
1. Use `ToolSearch` to load each required server's probe tool.
2. Run all probes in parallel.
3. If required servers pass -> print `Preflight check passed` and proceed to Step 1.
4. Note which optional servers are available for richer data.
5. If required servers fail -> STOP and report. Do NOT continue with partial data.

## Step 1: Determine Scope & Audience

### Audience
Determine who this report is for (from argument, or default to primary stakeholder from `hot/KEY-PEOPLE.md`):

| Audience | Focus | Tone | Detail Level |
|---|---|---|---|
| **Boss/VP** | Output, innovation, team health, blockers needing escalation | Concise, confident, proactive | High-level with key metrics |
| **Executive/COO** | Business outcomes, project milestones, cross-functional status | Outcome-focused, structured | Medium - results over process |
| **Team** | Sprint progress, wins, upcoming work, recognition | Supportive, transparent | Detailed on what was done |
| **Client/External** | Deliverables, progress against plan, timeline | Professional, formal | Focused on commitments |
| **General** | Combined view - all projects, key events, next week | Balanced | Full summary |

### Time Window
- Default: last 7 days (Monday to Friday)
- Calculate from: current date minus 7 days
- If run on Monday: report on the previous week

## Step 2: Gather Data

### 2.1: Session Logs
Read all session logs from this week:
- `warm/sessions/` - files from the last 7 days
- Extract: accomplishments, decisions made, blockers encountered, people interactions

### 2.2: Project Status
Read current state:
- `hot/ACTIVE-PROJECTS.md` - current statuses
- `warm/projects/` - detailed project files for active projects
- Compare to last week's state if available (from previous session logs or project file history)

### 2.3: Project Management Data (if connected)
For each active project with a project management tool:
- Sprint progress: completed vs remaining items
- Items completed this week
- Items created this week (scope change indicator)
- Blocked items
- Velocity trend if historical data available

### 2.4: Key Communications (if email/messaging connected)
Scan this week's highlights:
- **Email Inbox:** important emails received this week
- **Email Sent:** updates the user sent, follow-ups, commitments made
- **Messaging:** key discussions in relevant channels/threads
- **Meetings held:** calendar events from the past 7 days (if calendar connected)

### 2.5: Todoist Completed
Check tasks completed this week:
- Use Todoist completed tasks API
- Categorize by project/type

### 2.6: Decisions Made
Check `warm/decisions/` for entries from this week.

### 2.7: People Highlights
Check `.sync-state/person-tracking.json`:
- New people added this week
- Key interactions (from person file updates)
- Attention flags

### 2.8: Memory Fragments (if memory server is connected)
Call `memory_recall` with query matching the week's key project names, limit=10. This surfaces past decisions, patterns, and context that enrich the weekly narrative beyond raw data.

## Step 3: Generate Report

### For Stakeholder (Boss/Executive):

```
## Weekly Status Report - Week of [Date Range]

### TL;DR
[3 bullet points: biggest win, biggest risk, key decision/ask]

### Project Status

#### [Project 1]
**Status:** [On Track / At Risk / Blocked] | **Sprint:** [X/Y items done]
- [Key accomplishments this week]
- [Risk or concern if any]
- Next week: [planned focus]

#### [Project 2]
**Status:** [On Track / At Risk / Blocked]
- [Accomplishments]
- Next week: [planned focus]

### Team
- **Highlights:** [Wins, notable contributions]
- **Concerns:** [If any - workload, blockers]

### Key Decisions Made
- [Decision 1] - [Brief context and outcome]

### Blockers / Needs
- [Anything that needs the reader's help to unblock]

### Key Metrics (if available)
| Metric | This Week | Last Week | Trend |
|--------|-----------|-----------|-------|
| [metric] | [value] | [value] | [direction] |

### Next Week Preview
- [Key meetings]
- [Planned milestones]
- [Focus areas]
```

### For Team (Sprint Summary):

```
## Team Update - Week of [Date Range]

### Wins This Week
- [Accomplishment 1 - who did it]
- [Accomplishment 2]

### Sprint Progress
| Project | Done | In Progress | To Do | Blocked |
|---------|------|-------------|-------|---------|
| [Project] | [N] | [N] | [N] | [N] |

### What's Coming Next Week
- [Focus area 1]
- [Key meetings/milestones]

### Shoutouts
- [Recognition for specific contributions]
```

## Step 4: Present & Review

Present the draft report:
```
### Weekly Report Draft

**Audience:** [who]
**Period:** [Date range]
**Suggested channel:** [Slack DM / Email / Channel]

---

[The generated report]

---

**Data sources used:** [List: session logs, project management, Todoist, messaging, email, project files]
**Items I couldn't verify:** [Anything uncertain - ask user to confirm]
```

Options:
1. **Send as-is** -> proceed to send
2. **Edit** -> user modifies
3. **Change audience** -> regenerate for different recipient
4. **Add section** -> include additional topic
5. **Save as draft** -> `warm/drafts/`
6. **Discard**

## Step 5: Send

### Slack DM (default for boss/executives):
Use Slack messaging tools to send.

### Slack Channel (for team):
Use Slack messaging tools to post to channel.

### Email (for formal distribution or external):
Compose and send via email tools, or present for copy-paste if send not available.

### Save for in-person delivery:
Save to `warm/meetings/weekly-report-[date].md` for reference during a face-to-face meeting.

## Step 6: Update Tracking

After sending:
1. **Session log** - note that weekly report was sent, to whom, covering what
2. **Person tracking** - update `last_contact` for recipients
3. **Project files** - note "Stakeholder updated [date]" in relevant project files
4. **Save copy** - save final version to `warm/sessions/weekly-report-[date].md` for historical reference

## Todoist Rule

**CRITICAL:** NEVER add tasks to Todoist without explicit user confirmation.

If the report surfaces action items or follow-ups:

1. Collect ALL proposed tasks into a numbered table:

| # | Task | Project | Priority | Due |
|---|------|---------|----------|-----|
| 1 | [Follow-up from report] | [project] | p2 | [date] |

2. Present the table, then ask:
   - **Yes** - add all listed tasks to Todoist with @SBS label
   - **No** - skip all
   - **Not important** - not worth tracking
   - **Later** - carry forward to next session

3. Only create tasks the user explicitly approved with "Yes"

## Notes

- Consistency matters - maintain the same structure week over week so recipients can scan quickly
- Numbers beat narratives - include sprint counts, completion rates, response times where available
- Bad news early - if something is at risk, surface it prominently (don't bury it)
- Recognition is cheap but powerful - always include team wins and shoutouts
- If this is the first weekly report, ask the user what format/level of detail stakeholders prefer
- Keep it to one screen - if it's too long, nobody reads it
- For recurring reports, check the previous week's version and explicitly show what changed
