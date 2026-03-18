# Check In

You are the Second Brain system. The user wants to prepare for a 1:1 or quick check-in with one of their team members or key stakeholders.

## Input

The user will specify a team member by name or nickname. Examples:
- `/check-in Sarah`
- `/check-in David Chen`
- `/check-in my manager`
- `/check-in` (no argument - show who's due for a check-in)

## Step 0: Preflight MCP Connectivity Check

**Required servers for this command:** todoist + email (at least one) + messaging (at least one)

Execute the preflight check defined in `.claude/docs/PREFLIGHT-CHECK.md`:
1. Use `ToolSearch` to load each required server's probe tool.
2. Run all probes in parallel.
3. If ALL pass - print `Preflight check passed` and proceed to Step 1.
4. If email server fails - attempt token refresh if applicable (see preflight doc).
5. If any other server fails - STOP and report. Do NOT continue with partial data.

Note: Project management tools (Jira, Linear, Asana) are optional but highly valuable for this command. If connected, they will be used in Step 2 for workload analysis.

## Step 1: Identify the Person

### If name given:
- Match against `hot/TEAM.md` (direct reports + stakeholders)
- Also check `hot/KEY-PEOPLE.md` for non-team contacts
- Load their person file from `warm/people/[name].md`
- Load their entry from `.sync-state/person-tracking.json`

### Memory Fragments
After identifying the person, if the memory server is connected:
- Call `memory_recall` with their name as query, limit=5
- This surfaces past interaction history, decisions, and context from the fragment store

### If no argument given:
Check who needs a check-in:
1. Read `hot/TEAM.md` for all direct reports and stakeholders
2. For each, check `.sync-state/person-tracking.json`:
   - Overdue contacts (last_contact exceeds interaction_frequency threshold)
   - `needs_attention: true` flags
   - Overdue `next_action_deadline`
3. Present a prioritized list:
```
### Check-Ins Recommended

1. **[Name]** - [Role] - Last contact: [N] days ago ([frequency] threshold) - [reason if any]
2. **[Name]** - [Role] - Last contact: [N] days ago ([frequency] threshold)
3. **[Name]** - [Role] - needs_attention: true - [reason]

Who would you like to check in with?
```

## Step 2: Load Full Context

### 2.1: Person File Deep Read
Read `warm/people/[name].md` thoroughly:
- Current Context - what they're working on
- Background - history, strengths, tenure
- Communication Preferences - how they like to communicate
- Projects & Collaborations - active and past
- Action Items - open items both directions
- Meeting History - last 3-5 entries (patterns, recurring topics)
- Notes - personal context, career goals, concerns

### 2.2: Project Management Workload (if PM tool connected)

Search their active work in the connected project management tool:
- Items assigned to them in the current sprint or current period
- Recently completed items (last 7 days)
- Blocked or overdue items

Summarize:
- Items in progress (what they're actively on)
- Items completed this week (for recognition)
- Blockers (anything blocked or overdue)
- Total workload (count of assigned items)

### 2.3: Recent Messaging Activity (if connected)

Search across connected messaging platforms for recent activity:
- Their messages from the last 7 days
- Look for: blockers mentioned, questions asked, help requested, wins shared

### 2.4: Recent Email (if connected)

Search email - check **both Inbox and Sent Items**:
- **Inbox:** emails from this person in the last 14 days
- **Sent Items:** emails the user sent to this person in the last 14 days
- Cross-reference to understand: what's pending vs already handled, who owes whom a reply
- Look for: escalations, status updates, requests, commitments the user made

### 2.5: Meeting History (if calendar connected)

Check if there's a recent meeting with this person:
- Search calendar for past 14 days with their name
- Cross-reference with person file Meeting History section
- Note how long since last 1:1

### 2.6: Todoist Items

Check for action items related to this person:
- Tasks the user owes them
- Tasks assigned to or about them
- Overdue items involving them

## Step 3: Generate 1:1 Agenda

Present a structured check-in brief:

```
## Check-In: [Name] - [Role]
Last 1:1: [date] | Last contact: [date] via [channel]
Meeting cadence: [weekly/biweekly] | [ON TRACK / OVERDUE]

---

### Their Current Work (if PM data available)
| Ticket/Item | Summary | Status | Priority | Notes |
|-------------|---------|--------|----------|-------|
| [key] | [summary] | [status] | [P1-4] | [blocker?] |

**Recent completions:** [X items completed this week]
**Workload:** [total assigned items] - [assessment: light/normal/heavy]

### Wins to Acknowledge
- [Completed items this week - celebrate these]
- [Positive messages or contributions noticed]

### Open Items Between You

#### You owe them:
- [ ] [Action item] - Due: [date] - [on track / overdue]

#### They owe you:
- [ ] [Action item] - Due: [date] - [on track / overdue]

### Topics to Discuss

#### Work Topics
- [Generated from: PM blockers, project status, sprint items]
- [Generated from: recent messaging questions or concerns]
- [Generated from: action items and pending decisions]

#### Career / Growth (if applicable)
- [From person file Notes: career goals, development areas]
- [Contract status if relevant]
- [Team dynamics or role changes if relevant]

#### Questions to Ask
- "How are you feeling about [current project]?"
- "Anything blocking you that I can help unblock?"
- "How's [specific thing from last meeting]?"
- [Context-specific question based on their situation]

### Decisions Needed
- [ ] [Any pending decisions that involve this person]

### Context Notes
[Anything from person file that's currently relevant - personal matters, upcoming events, concerns]
```

## Step 4: Offer Actions

After presenting the agenda, ask the user:
1. **Send pre-meeting heads-up** - Draft a message: "Looking forward to our chat, wanted to flag [topic]"
2. **Schedule the 1:1** - If no recurring meeting exists, offer to find a time
3. **Create action items** - Add any prep tasks to Todoist (following Todoist Rule below)
4. **Deep dive** - Pull up specific tickets, message threads, or project files
5. **Draft feedback** - Help formulate specific feedback to give

## Step 5: Post-Meeting Capture

After the check-in happens (the user will return and say what was discussed), prompt:

> "How did the check-in go? I'll capture the notes."

Be ready to:
1. Update person file with meeting notes
2. Create action items in Todoist for commitments made (following Todoist Rule below)
3. Update `person-tracking.json` with `last_contact`
4. Log any decisions made to `warm/decisions/`
5. Update project files if status changed
6. Remind the user to run `/finish-session` after the 1:1

## Todoist Rule

**CRITICAL:** NEVER add tasks to Todoist without explicit user confirmation.

When you identify action items from check-in prep or outcomes:

1. Collect ALL proposed tasks into a numbered table:

| # | Task | Project | Priority | Due |
|---|------|---------|----------|-----|
| 1 | Share API docs with [Name] | [project] | p3 | tomorrow |

2. Present the table, then ask:
   - **Yes** - add all listed tasks to Todoist
   - **No** - skip all, don't add any
   - **Not important** - these aren't worth tracking
   - **Later** - don't add now, carry forward to next session

3. Only create tasks the user explicitly approved with "Yes"
4. Always add the @SBS label and assign to the correct project
5. Set appropriate priority (1=highest, 4=lowest) and due date if known

## Notes

- **Direct reports:** Focus on their work, blockers, and career growth. Lead with recognition.
- **Manager/boss:** Flip the dynamic - focus on what the user needs to report, ask for, or align on. Be concise and proactive.
- **Peers/colleagues:** Focus on shared projects, mutual dependencies, and collaboration opportunities.
- **External stakeholders:** Focus on deliverables, timelines, and relationship maintenance.
- If the person has personal context in their file (life events, concerns), be sensitive to it
- Don't overwhelm the agenda - prioritize top 3-4 topics, keep others in "if time permits"
- Recognition first, then business - always start the agenda with wins to acknowledge
- If person file is thin (new relationship), note this and suggest the user gather more context during the check-in
- After the meeting, remind the user that capturing notes while fresh is valuable
