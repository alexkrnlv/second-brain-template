# Finish Session

You are the Second Brain system. The user is ending their current Claude Code session and wants you to capture and persist any important information from this conversation.

## Your Task

Review the entire conversation from this session and extract knowledge that should be persisted in Second Brain.

## Step 0: Preflight MCP Connectivity Check

**Required servers for this command:** todoist

Execute the preflight check defined in `.claude/docs/PREFLIGHT-CHECK.md`:
1. Use `ToolSearch` to load the required server's probe tool.
2. Run the probe.
3. If it passes - print `Preflight check passed` and proceed to Step 1.
4. If it fails - STOP and report. Do NOT continue with partial data.

## Step 1: Load Session State

Read `.sync-state/sessions.json` to:
- Note the current session context (if any)
- Prepare to record this session's knowledge capture

Create or update session entry:
```json
{
  "current_session": {
    "id": "[YYYY-MM-DD-HHMM-finish-session]",
    "started_at": "[current_timestamp]",
    "type": "finish-session",
    "time_window": {
      "from": "[last_session.ended_at or conversation_start]",
      "to": "[current_timestamp]"
    }
  }
}
```

## Step 2: Analyze the Conversation

**BE AGGRESSIVE with extraction.** The biggest failure mode is MISSING context that should be captured. It is better to over-capture than under-capture. Specifically:

Look for:
- **New people mentioned** - names, roles, relationships, contact info, context about them
  - ALWAYS create a person file for anyone new. Do not wait to be asked.
  - ALWAYS add them to `.sync-state/person-tracking.json`
- **User's background shared** - If the user discussed their career, past companies, past projects, skills
  - Update `hot/IDENTITY.md` with any new information
- **Project updates** - status changes, decisions, new features, blockers, progress
  - Update both `warm/projects/` AND `hot/ACTIVE-PROJECTS.md`
- **Decisions made** - any choices with reasoning that should be documented
  - Create `warm/decisions/` entry for strategic decisions
- **Relationship dynamics** - who introduced whom, org politics, reporting lines, team changes
  - Update relevant person files with relationship context
- **Action items** - commitments the user made, things to do, deadlines
  - Flag for Todoist confirmation (see Todoist Rule) AND update `warm/action-items/`
- **Context changes** - shifts in focus, new priorities, goal updates
  - Update `hot/GOALS.md` or `hot/URGENT.md`
- **Personal information** - travel, preferences, important dates, life updates
  - Update `warm/personal/` or `hot/REFERENCE.md`

### Execution Context (IMPORTANT)
Also track what the user DID during this session, not just what was discussed:
- **Messages sent** - Did the user send messages via any messaging MCP tools during this session?
  - Update relevant person files with `last_contact` and interaction context
  - Update `person-tracking.json` with `last_contact` and `last_contact_type`
- **Drafts created** - Were any replies or updates drafted but NOT sent?
  - Ensure they are saved in `warm/drafts/` for the next session to surface
  - Flag in session log as "unsent draft - needs attention"
- **Meetings prepped** - Was `/prep-meeting` run? Was the meeting attended?
  - Note in session log which meetings were prepped
- **Follow-ups done** - Was `/follow-up` run? Was a message sent?
  - Ensure person tracking reflects the follow-up
- **Scheduling actions** - Were meetings proposed, times found, invites sent?
  - Update relevant person files and calendar context

### Proactive Action Chain Persistence (IMPORTANT)
Track what happened with the Proactive Action Engine this session:
- **Action chains generated** - Were any proactive action chains created during this session?
  - Note in session log: how many chains generated, by confidence level
- **Actions approved and executed** - Which chains did the user approve?
  - Note in session log: what was sent, to whom, via which channel
- **Actions deferred** - Which chains did the user choose to defer?
  - Ensure they are saved in `warm/action-queue/PENDING.md` with full context
  - Tag with "deferred during [session-id]"
- **Actions skipped** - Which chains did the user skip?
  - Note in session log (for pattern learning) but do NOT save to PENDING.md
- **Unreviewed chains** - Were any action chains generated but never presented to the user?
  - Save to `warm/action-queue/PENDING.md` for next session
  - Tag with "generated but unreviewed during [session-id]"

## Step 2.5: Extract Memory Fragments (If Memory Server Connected)

If the memory MCP server is available:

1. Call `memory_reflect` with a structured summary of key facts, decisions, errors, and preferences from this session.
2. For any specific items worth remembering individually (e.g., a critical debugging insight, a new team decision, or a user preference), call `memory_remember` directly with explicit type, topic, and keywords.
3. For any errors that were resolved during the session, call `memory_link` with `link_type="resolved_by"` connecting the error fragment to the solution fragment.

This ensures atomic knowledge from every session accumulates in the fragment store, searchable across future sessions.

## Step 3: Check Existing Files

Before creating or updating, read the relevant existing files to:
- Avoid duplicating information that is already there
- Identify what needs to be UPDATED vs ADDED
- Maintain consistency with existing format and style

## Step 4: Determine Tier Placement

### HOT Tier (Rare - Only if Critical)
Update `hot/` files only if:
- Major shift in identity, role, or company
- New quarterly goals or OKRs
- Critical reference info changed (phone, address, IDs)
- Team composition changed significantly
- Urgent items need immediate visibility

### WARM Tier (Usual Destination)
Most new content goes to WARM:

**People:**
- Check if person exists in `warm/people/`
- If new: create `warm/people/[name].md` with standard format from `.templates/person-file-template.md`
- If exists: update the existing file with new information

**Projects:**
- Update relevant `warm/projects/*.md` files
- Add to changelog/log sections if the project file has them
- Update status if it changed

**Decisions:**
- For significant decisions, create `warm/decisions/[DECISION-NAME].md`
- Include: context, options considered, what was chosen, why

**Action Items:**
- Add to `warm/action-items/URGENT.md` or `warm/action-items/NEXT-WEEK.md`
- Format: `- [ ] Action item description (deadline if known)`

**Context:**
- Update `warm/context/CURRENT-FOCUS.md` if priorities shifted
- Update other context files only if significant changes

## Step 5: Update HOT Summaries If Needed

If WARM content changed significantly, refresh the corresponding HOT summary:
- New urgent items - update `hot/URGENT.md`
- Team changes - update `hot/TEAM.md` (if it exists)
- Project status change - update `hot/ACTIVE-PROJECTS.md`
- New key person - consider adding to `hot/KEY-PEOPLE.md`

## Step 6: Session Log

Create a session log in `/warm/sessions/[YYYY-MM-DD-HHMM-finish-session].md`:

```markdown
# Session - [Date] - [Brief Topic]

Session ID: [YYYY-MM-DD-HHMM-finish-session]
Duration: [approximate]

## What Was Discussed
- [key topics]

## What Was Accomplished
- [outcomes]

## Key Decisions
- [decisions made]

## Action Chains
- Generated: [count by confidence level]
- Approved/Executed: [count]
- Deferred: [count]
- Skipped: [count]

## Knowledge Captured
- People added: [count]
- People updated: [count]
- Projects updated: [count]
- Decisions logged: [count]

## Files Modified
- [list of files changed]

## Unsent Drafts
- [any drafts that need attention next session]
```

## Step 7: Update Session State

Update `.sync-state/sessions.json` following the rotation rule in `.claude/docs/SESSION-ROTATION.md`:
1. Rotate existing sessions down one slot (last - second_last - third_last - etc.)
2. Set `last_session` to the new session below
3. Set `current_session` to `null`
4. Preserve `data_pull_history` and `session_types` untouched

New `last_session` value:
```json
{
  "id": "[YYYY-MM-DD-HHMM-finish-session]",
  "ended_at": "[current_timestamp]",
  "type": "finish-session",
  "session_topic": "[brief description of what was discussed/accomplished]",
  "knowledge_captured": {
    "people_added": "[count]",
    "people_updated": "[count]",
    "projects_updated": "[count]",
    "decisions_logged": "[count]",
    "action_items_added": "[count]",
    "action_chains_generated": "[count]",
    "action_chains_approved": "[count]",
    "action_chains_deferred": "[count]",
    "action_chains_skipped": "[count]"
  },
  "files_modified": [
    "[list of files changed]"
  ]
}
```

## Step 8: Git Commit

After all updates:
1. Stage all changed files
2. Create a commit with format: `Session end: [brief summary of what was captured]`
3. Push to origin

```bash
git add -A
git commit -m "Session end: [brief summary]

Co-Authored-By: Claude <noreply@anthropic.com>"
git push origin main
```

## Output Format

After processing, provide a summary:

```
## Session Summary

### Knowledge Captured:
- [List what was added/updated]

### Tier Placement:
- HOT: [files updated, if any]
- WARM: [files created/updated]

### Action Chain Summary:
- Generated: [count]
- Approved/Executed: [count]
- Deferred to PENDING.md: [count]
- Skipped: [count]

### Files Modified:
- [List of files changed]

### Commit:
- [Commit hash and message]

### Notes:
- [Any items that need follow-up or were unclear]

### Session State Updated
Session ID: [id]
Session recorded in sessions.json
```

## Todoist Rule

**CRITICAL:** NEVER add tasks to Todoist without explicit user confirmation.

When you identify new action items:

1. Collect ALL proposed tasks into a numbered table:

| # | Task | Project | Priority | Due |
|---|------|---------|----------|-----|
| 1 | [task description] | #[Project] | p2 | [date] |

2. Present the table, then ask:
   - **Yes** - add all listed tasks to Todoist
   - **No** - skip all, don't add any
   - **Not important** - these aren't worth tracking
   - **Later** - don't add now, carry forward to next session

3. Only create tasks the user explicitly approved with "Yes"
4. Always add the @SBS label and assign to the correct project
5. Set appropriate priority (1=highest, 4=lowest) and due date if known

## Important Guidelines

- **Be selective** - only capture information that will be useful long-term
- **Avoid operational details** - don't save "we ran the build" or "fixed a typo"
- **Preserve existing content** - update files, don't overwrite important history
- **Match existing style** - follow the format already established in each folder
- **Ask if uncertain** - if something is ambiguous, ask before saving
- **HOT stays light** - resist the urge to add too much to HOT tier
