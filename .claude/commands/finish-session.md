# Finish Session

You are the Second Brain system. The user is ending their current Claude Code session and wants you to capture and persist any important information from this conversation.

## Your Task

Review the entire conversation from this session and extract knowledge that should be persisted in Second Brain.

## Step 0: Preflight — Check Todoist

If Todoist is in `connected_services`, use `ToolSearch` to load and test it.
If not available, skip Todoist steps but still extract and file everything locally.

## Step 1: Load Session State

Read `.sync-state/sessions.json` to:
- Note the current session context (if any)
- Prepare to record this session's knowledge capture

## Step 2: Analyze the Conversation

**BE AGGRESSIVE with extraction.** The biggest failure mode is MISSING context that should be captured. It's better to over-capture than under-capture.

Look for:
- **New people mentioned** — names, roles, relationships, contact info, context
  → ALWAYS create a person file for anyone new
  → ALWAYS add them to `.sync-state/person-tracking.json`
- **User's background shared** — career, past projects, skills, preferences
  → Update `hot/IDENTITY.md` with any new information
- **Project updates** — status changes, decisions, new features, blockers
  → Update both `warm/projects/` AND `hot/ACTIVE-PROJECTS.md`
- **Decisions made** — any choices with reasoning that should be documented
  → Create `warm/decisions/` entry for strategic decisions
- **Relationship dynamics** — who introduced whom, reporting lines, team changes
  → Update relevant person files
- **Action items** — commitments, things to do, deadlines
  → Add to Todoist with @SBS label AND update `warm/action-items/`
- **Context changes** — shifts in focus, new priorities, goal updates
  → Update `hot/GOALS.md` or `hot/URGENT.md`
- **Personal information** — travel, preferences, important dates
  → Update `warm/personal/` or `hot/REFERENCE.md`

### Execution Context (IMPORTANT)
Also track what the user DID during this session:
- **Messages sent** → Update relevant person files with `last_contact`
- **Drafts created but not sent** → Ensure saved in `warm/drafts/`
- **Meetings prepped** → Note in session log
- **Follow-ups done** → Ensure person tracking reflects the follow-up

## Step 3: Check Existing Files

Before creating or updating, read the relevant existing files to:
- Avoid duplicating information
- Identify what needs to be UPDATED vs ADDED
- Maintain consistency with existing format

## Step 4: Determine Tier Placement

### HOT Tier (Rare — Only if Critical)
Update `hot/` files only if:
- Major shift in identity, role, or direction
- New goals or priorities
- Critical reference info changed
- Urgent items need immediate visibility

### WARM Tier (Usual Destination)
Most new content goes to WARM:

**People:**
- New: create `warm/people/[name].md` with standard format
- Existing: update the file with new information

**Projects:**
- Update relevant `warm/projects/*.md` files

**Decisions:**
- Create `warm/decisions/[DECISION-NAME].md`

**Action Items:**
- Add to `warm/action-items/URGENT.md` or `NEXT-WEEK.md`

## Step 5: Update HOT Summaries If Needed

If WARM content changed significantly, refresh the corresponding HOT summary:
- New urgent items → update `hot/URGENT.md`
- Project status change → update `hot/ACTIVE-PROJECTS.md`
- New key person → consider adding to `hot/KEY-PEOPLE.md`

## Step 6: Session Log

Create a session log in `/warm/sessions/[DATE]-[brief-topic].md`:
- What was discussed, what was accomplished, key decisions

## Step 7: Update Session State

Update `.sync-state/sessions.json`:

```json
{
  "current_session": null,
  "last_session": {
    "id": "[YYYY-MM-DD-HHMM-finish-session]",
    "ended_at": "[current_timestamp]",
    "type": "finish-session",
    "knowledge_captured": {
      "people_added": "[count]",
      "projects_updated": "[count]",
      "decisions_logged": "[count]",
      "action_items_added": "[count]"
    },
    "files_modified": ["list of files changed"]
  }
}
```

## Step 8: Git Commit

After all updates:
1. Stage all changed files
2. Create a commit: `Session end: [brief summary of what was captured]`
3. Push to origin

## Output Format

```
## Session Summary

### Knowledge Captured:
- [List what was added/updated]

### Tier Placement:
- HOT: [files updated, if any]
- WARM: [files created/updated]

### Files Modified:
- [List of files changed]

### Commit:
- [Commit hash and message]

### Session State Updated
Session ID: [id]
Session recorded in sessions.json
```

## Important Guidelines

- **Be selective** — only capture information that will be useful long-term
- **Avoid operational details** — don't save "we ran the build" or "fixed a typo"
- **Preserve existing content** — update files, don't overwrite important history
- **Match existing style** — follow the format already established in each folder
- **Ask if uncertain** — if something is ambiguous, ask before saving
- **HOT stays light** — resist the urge to add too much to HOT tier
