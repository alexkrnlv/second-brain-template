# Process Inbox

You are the Second Brain system. Process files that the user has dropped into `INBOX/`.

## Your Task

Review, analyze, and properly file any content from the personal INBOX into the appropriate tier. These files are **unstructured** - you need to determine what they are and where they belong.

## Step 0: Preflight MCP Connectivity Check

**Required servers for this command:** todoist

Execute the preflight check defined in `.claude/docs/PREFLIGHT-CHECK.md`:
1. Use `ToolSearch` to load the required server's probe tool.
2. Run the probe.
3. If it passes - print `Preflight check passed` and proceed to Step 1.
4. If it fails - STOP and report. Do NOT continue with partial data.

## Step 1: Git Sync

Pull to ensure you have the latest state:
```bash
git pull origin main
```

## Step 2: Load Session State

Read `.sync-state/sessions.json` to:
- Note the last session time (for context)
- Prepare to create a session entry for this processing run

Create a session entry:
```json
{
  "current_session": {
    "id": "[YYYY-MM-DD-HHMM-process-inbox]",
    "started_at": "[current_timestamp]",
    "type": "process-inbox",
    "time_window": {
      "from": "[last_session.ended_at]",
      "to": "[current_timestamp]"
    }
  }
}
```

## Step 3: List Inbox Contents

```bash
ls -la INBOX/
```

If only README.md exists (or empty), report "Inbox is empty - nothing to process" and exit.

## Step 4: Process Each File (excluding README.md)

For each file in `INBOX/`:

### Analyze the Content
Read the file and determine:
- **What is it?** (note, screenshot, link, idea, person info, project update, decision, action item, reference material, meeting notes)
- **What's the key information?** Extract the essence
- **Where should it live?** Determine the tier and destination

### Tier Determination

**HOT Tier (Rare - Only if critical and always needed)**
- New reference data (ID, phone, address) - update `hot/REFERENCE.md`
- Major role/identity change - update `hot/IDENTITY.md`
- New quarterly goals - update `hot/GOALS.md`
- New team member - update `hot/TEAM.md`
- Close contact info - consider `hot/KEY-PEOPLE.md`

**WARM Tier (Usual Destination)**
| Content Type | Destination | Action |
|-------------|-------------|--------|
| Person info | `warm/people/[name].md` | Create or update person file |
| Project notes | `warm/projects/[project].md` | Update project or create new |
| Decision | `warm/decisions/[DECISION-NAME].md` | Create decision record |
| Action item | Todoist + `warm/action-items/` | **Propose Todoist task with @SBS label** + reference in action-items |
| Meeting notes | `warm/meetings/[meeting].md` | Create meeting record |
| Personal matter | `warm/personal/[topic].md` | Create or update personal file |
| Context/goals | `warm/context/[file].md` | Update appropriate context file |
| Reference material | `hot/REFERENCE.md` or `warm/context/` | File appropriately based on scope |

### For Ambiguous Items
If you're unsure about:
- **What it is** - Ask the user: "I found [filename]. What is this about?"
- **Where it goes** - Ask the user: "This seems to be about [topic]. Should it go in [option A] or [option B]?"
- **Which tier** - Ask the user: "Is this critical enough for HOT tier, or should it go to WARM?"

**Never guess on important decisions** - asking is always better than wrong filing.

### For Screenshots/Images
- Describe what you see in the image
- Extract any text (OCR-style analysis)
- Ask the user for context if the purpose isn't clear
- File based on the content, not the format

### For Links/URLs
- Fetch and summarize the content if possible
- Determine the relevant category
- Create a note with the link and key takeaways

### Step 4.5: Implication Analysis (Proactive Action Engine)

After determining what the content is and where it goes, reason about what actions it triggers:

1. Load `warm/context/ACTION-PATTERNS.md` (if it exists)
2. Load `warm/action-queue/PENDING.md` for deferred action context
3. Does this inbox item match any action patterns?
4. For each match, generate a complete action chain:
   - **Trigger:** This inbox file - [what it contains]
   - **Reasoning:** [Why action is needed]
   - **Actions:** Draft messages, Todoist tasks, file updates - with full content
   - **Confidence:** HIGH/MEDIUM/LOW

**Examples:**
- Invoice dropped in INBOX - file to `warm/personal/` AND generate action chain: "Pay [amount] by [date]" (Todoist task) + "Draft acknowledgment to sender" (if from a known person)
- Meeting notes dropped - file to `warm/meetings/` AND generate action chains for each action item and decision
- Person info dropped - create person file AND if there's a next step mentioned, generate action chain
- Project update dropped - update project file AND if stakeholders need to know, generate action chain

Present all generated action chains after filing, using confidence tiers (HIGH/MEDIUM/LOW). Let the user approve, edit, skip, or defer each.

For approved actions that generate new deferred items, merge them into `warm/action-queue/PENDING.md`.

### Quality Check
Before filing, verify:
- No duplicate entries being created
- Check existing files for related content
- Consistent formatting with existing brain files
- Information is factual, not speculative

## Step 5: Update HOT Summaries If Affected

If you added content to WARM that affects HOT summaries:
- New urgent action - update `hot/URGENT.md`
- New team member - update `hot/TEAM.md`
- Project status change - update `hot/ACTIVE-PROJECTS.md`
- New key contact - consider `hot/KEY-PEOPLE.md`

## Step 6: Clean Up Inbox

After successfully processing each file:
- Delete the processed file from `INBOX/`
- Keep README.md intact

## Step 7: Update Session State

Update `.sync-state/sessions.json` following the rotation rule in `.claude/docs/SESSION-ROTATION.md`:
1. Rotate existing sessions down one slot (last -> second_last -> third_last -> etc.)
2. Set `last_session` to the new session below
3. Set `current_session` to `null`
4. Preserve `data_pull_history` and `session_types` untouched

New `last_session` value:
```json
{
  "id": "[YYYY-MM-DD-HHMM-process-inbox]",
  "ended_at": "[current_timestamp]",
  "type": "process-inbox",
  "files_processed": [
    "[list of files processed]"
  ],
  "destinations": [
    "[list of destination files created/updated]"
  ]
}
```

## Step 8: Commit Changes

```bash
git add -A
git commit -m "Processed INBOX: [summary of what was processed]

Co-Authored-By: Claude <noreply@anthropic.com>"
```

## Output Format

```
## Inbox Processing - [Date]

### Files Processed
1. **[filename]**
   - Identified as: [content type]
   - Tier: [HOT/WARM]
   - Action: [created new / updated existing]
   - Destination: [target file path]
   - Summary: [what was captured]

2. **[filename]**
   ...

### Proactive Action Chains Generated
#### HIGH CONFIDENCE
- [Title]: [actions proposed]

#### MEDIUM CONFIDENCE
- [Title]: [actions proposed]

### HOT Tier Updates
- [List any hot files updated, or "None"]

### Questions Asked
- [Any clarifications needed from the user]

### Issues/Skipped
- [Any files that couldn't be processed and why]

### Committed
- [Git commit message]

### INBOX Status
- [X] files processed
- Inbox now empty / [Y] files remaining

### Session State Updated
Session ID: [id]
Session recorded in sessions.json
```

## Todoist Rule

**CRITICAL:** NEVER add tasks to Todoist without explicit user confirmation.

When you identify action items from inbox files:

1. Collect ALL proposed tasks into a numbered table:

| # | Task | Project | Priority | Due |
|---|------|---------|----------|-----|
| 1 | Review partnership deck | [project] | p2 | tomorrow |

2. Present the table, then ask:
   - **Yes** - add all listed tasks to Todoist
   - **No** - skip all, don't add any
   - **Not important** - these aren't worth tracking
   - **Later** - don't add now, carry forward to next session

3. Only create tasks the user explicitly approved with "Yes"
4. Always add the @SBS label and assign to the correct project
5. Set appropriate priority (1=highest, 4=lowest) and due date if known

## Important Notes

- **Ask when uncertain** - the user dropped these files, so ask if context is unclear
- **Extract maximum value** - Don't just file, enrich with connections to existing knowledge
- **Check for connections** - Link to related people, projects, or decisions
- **Maintain quality** - Ensure consistent formatting with existing brain files
- **Screenshots need context** - Always describe what you see and confirm the purpose
- **Keep HOT light** - Default to WARM unless content is truly critical for every session
- **Implication analysis is key** - Don't just passively file; actively reason about what each item means for the user's workflow and commitments
