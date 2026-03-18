# Organize Brain

You are the Second Brain system. The user wants you to perform maintenance and quality checks on the knowledge repository.

## Your Task

Validate, clean, and organize the Second Brain content across all three tiers. This is a deep maintenance operation - report findings, ask for resolution, then execute.

## Step 0: Preflight MCP Connectivity Check

**Required servers for this command:** todoist

Execute the preflight check defined in `.claude/docs/PREFLIGHT-CHECK.md`:
1. Use `ToolSearch` to load the required server's probe tool.
2. Run the probe.
3. If it passes - print `Preflight check passed` and proceed to Step 1.
4. If it fails - STOP and report. Do NOT continue with partial data.

## Step 1: Git Sync

Pull the latest changes to ensure you're analyzing complete data:
```bash
git pull origin main
```

## Step 2: Load Session State

Read `.sync-state/sessions.json` to:
- Note when each data source was last checked
- Determine time since last organize-brain run
- Prepare to create a session entry

Create a session entry:
```json
{
  "current_session": {
    "id": "[YYYY-MM-DD-HHMM-organize-brain]",
    "started_at": "[current_timestamp]",
    "type": "organize-brain",
    "time_window": {
      "from": "[last_session.ended_at]",
      "to": "[current_timestamp]"
    }
  }
}
```

## Step 3: Tier Health Check

### HOT Tier Analysis
```bash
du -sh hot/
wc -c hot/*.md
```

**Targets:**
- Total size: < 20KB
- Files: 6-7 (IDENTITY, GOALS, REFERENCE, TEAM, KEY-PEOPLE, ACTIVE-PROJECTS, URGENT)

**Flags:**
- WARNING: If HOT > 25KB: Content needs condensing
- WARNING: If any HOT file > 5KB: Consider summarizing further
- CRITICAL: If HOT > 40KB: Urgent - move detail to WARM

### WARM Tier Analysis
```bash
du -sh warm/
```

**Expected Structure:**
- `warm/people/` - Full person files
- `warm/projects/` - Full project details
- `warm/decisions/` - Active/recent decisions
- `warm/meetings/` - Last 6 weeks only
- `warm/sessions/` - Last 2 weeks only
- `warm/action-items/` - Current action items
- `warm/personal/` - Active personal matters
- `warm/context/` - Detailed context files
- `warm/action-queue/` - Pending proactive actions
- `warm/drafts/` - Queued messages

### COLD Tier Analysis
```bash
du -sh cold/
```

Check that:
- `cold/INDEX.md` is up to date (if it exists)
- All archived files have summaries in `cold/summaries/`
- Files are organized by date (meetings in YYYY-MM folders)

## Step 4: Duplicate Detection

### People
Scan all files in `warm/people/`:
- Look for similar names (fuzzy match): "John Smith" vs "Smith, John" vs "J. Smith"
- Check for same person mentioned differently in roster vs individual files
- Cross-reference with `hot/TEAM.md` and `hot/KEY-PEOPLE.md`
- Flag potential duplicates for review

### Projects
Check `warm/projects/`:
- Same project mentioned in multiple files?
- Orphaned references (project mentioned elsewhere but no dedicated file)?
- Cross-reference with `hot/ACTIVE-PROJECTS.md`

## Step 5: Data Source Freshness Check

Check `.sync-state/sessions.json` to assess data source staleness.

### Generate Freshness Report
For each data source in `data_pull_history`:
1. Calculate time since `last_pull`
2. Apply freshness thresholds:
   - FRESH (< 24 hours): OK
   - STALE (24-72 hours): Should update soon
   - VERY STALE (> 72 hours): Needs attention
   - NEVER PULLED: Set up needed

3. Update `.sync-state/data-freshness-report.md` with current status table

### People Attention Check

**Staleness guard:** Person-tracking data is only updated during `/start-day` and `/end-day` (which pull live data from messaging, email, etc.). Organize-brain does NOT pull live data - it only reads what's already recorded.

Before reporting people needing attention:
1. Check when `person-tracking.json` was last updated (compare timestamps against last `/start-day` or `/end-day` session in `sessions.json`)
2. If person-tracking data is **>24 hours old**, add this caveat to the People Needing Attention section:
   > **Note:** Person contact data is ~[X] hours/days old (last updated by [session type] on [date]). Actual contact may have occurred since then. Run `/start-day` or `/end-day` for accurate contact data.
3. If person-tracking data is **>72 hours old**, skip the detailed people table entirely and instead report:
   > **Skipped:** Person-tracking data is [X] days stale. Run `/start-day` or `/end-day` first for accurate contact reporting.

When reporting (if data is fresh enough):
- `last_contact` vs `interaction_frequency`
- Daily contact threshold: 3 days since last contact
- Weekly contact threshold: 10 days since last contact
- Monthly contact threshold: 35 days since last contact
- Quarterly contact threshold: 100 days since last contact
- Flag people with `needs_attention: true`

### Content Staleness
Flag files not updated in significant time:
- People files with placeholder content ("TBD", "TODO", "Unknown")
- Projects marked as active but no updates in 30+ days
- Decisions with incomplete reasoning

Check for outdated dates:
- References to past years that should be updated
- Deadlines that have passed
- Meetings/events that already occurred

## Step 6: Archival Candidates

Identify content that should move from WARM to COLD:

**Meetings (6+ weeks old):**
- List all meeting files in `warm/meetings/` older than 6 weeks

**Sessions (2+ weeks old):**
- List all session files in `warm/sessions/` older than 2 weeks

**People (6+ months inactive):**
- Check person-tracking.json for long-inactive people

**Decisions (Implemented/Closed):**
- Scan for decisions marked as resolved

**Projects (Completed):**
- Scan for projects marked as done

## Step 7: Conflict Detection

Look for contradictions:
- Same person with different info in different files
- Project status conflicts (marked done in one place, active in another)
- Decision reversals not documented
- HOT summary out of sync with WARM detail

## Step 7.5: Memory Store Health

If the memory server is connected:
- Call `memory_stats` to review fragment store health (total fragments, types, topics, DB size)
- Call `memory_consolidate` with `aggressive=true` for deep cleanup during maintenance
- Cross-reference memory fragments with markdown files:
  - Are there stale fragments that should be deleted?
  - Are there fragments that contradict current HOT tier files?
- Include fragment store stats in the organization report

## Step 8: Completeness Check

Ensure consistency:
- All people in `hot/TEAM.md` or `hot/KEY-PEOPLE.md` have files in `warm/people/`
- All projects in `hot/ACTIVE-PROJECTS.md` have files in `warm/projects/`
- All major decisions are logged in `warm/decisions/`

## Step 9: Inbox Cleanup

Process any items in `INBOX/`:
- Determine appropriate destination (HOT rare, WARM usually)
- Create/update target file
- Remove from inbox after processing

## Step 10: Archive Completed Items + Refresh HOT Summaries

### Archive completed action items
In `warm/action-items/`:
- Move completed items to an archive section or remove
- Clear items that are no longer relevant

### Refresh HOT Summary Files
Compare HOT tier summaries with their WARM sources and update if drifted:

- **`hot/TEAM.md`** - cross-reference with `warm/people/` files. Update roles, statuses, or team changes.
- **`hot/ACTIVE-PROJECTS.md`** - cross-reference with `warm/projects/*.md`. Update project statuses, add new projects, remove completed ones.
- **`hot/KEY-PEOPLE.md`** - cross-reference with `warm/people/*.md`. Ensure key contacts are current.

Only update if there's actual drift. Don't touch files that are already in sync.

## Step 11: Report Findings

Do NOT auto-fix everything. Present findings for user review.

## Step 12: Interactive Resolution

After presenting the report, **ask questions to resolve ambiguous items**:

### For Potential Duplicates
Ask: "Are [Person A] and [Person B] the same person? If yes, which file should be the primary one?"

### For Conflicts
Ask: "I found conflicting information: [describe conflict]. Which is correct?"

### For Incomplete Data
Ask: "I found incomplete entries. Do you want me to:
1. Remove them
2. Keep as placeholders
3. Do you have the missing info now?"

### For Stale Content
Ask: "These items appear outdated: [list]. Should I:
1. Update the dates/status
2. Archive to COLD
3. Delete them
4. Leave as-is (still relevant)"

### For Archival Candidates
Ask: "These files are candidates for cold storage: [list]. Approve archival?"

**Continue asking until all flagged items are resolved, then make the fixes and commit.**

## Step 13: Update Session State

Update `.sync-state/sessions.json` following the rotation rule in `.claude/docs/SESSION-ROTATION.md`:
1. Rotate existing sessions down one slot (last -> second_last -> third_last -> etc.)
2. Set `last_session` to the new session below
3. Set `current_session` to `null`
4. Preserve `data_pull_history` and `session_types` untouched

New `last_session` value:
```json
{
  "id": "[YYYY-MM-DD-HHMM-organize-brain]",
  "ended_at": "[current_timestamp]",
  "type": "organize-brain",
  "maintenance_summary": {
    "tier_health": "[OK/WARNING/CRITICAL]",
    "files_archived": "[count]",
    "duplicates_resolved": "[count]",
    "conflicts_resolved": "[count]",
    "inbox_processed": "[count]",
    "urgent_md_cleaned": "[true/false]",
    "data_freshness_report_updated": "[true/false]"
  }
}
```

## Step 14: Commit Changes

```bash
git add -A
git commit -m "[Maintenance] Brain organization: [Date]

- Tier health: [status]
- Files archived: [count]
- Issues resolved: [count]

Co-Authored-By: Claude <noreply@anthropic.com>"
```

## Output Format

```
## Brain Organization Report - [Date]

### Tier Health
| Tier | Size | Files | Status |
|------|------|-------|--------|
| HOT | [X]KB | [N] | [OK/WARNING/CRITICAL] |
| WARM | [X]KB | [Y] | [OK/WARNING] |
| COLD | [X]KB | [Y] | [OK] |

### Data Source Freshness
| Source | Status | Last Pull | Age | Action Needed |
|--------|--------|-----------|-----|---------------|
| [source] | [FRESH/STALE/VERY STALE] | [date] | [hours] | [action] |

### People Needing Attention
| Person | Frequency | Last Contact | Days Since | Reason |
|--------|-----------|--------------|------------|--------|
| [name] | [freq] | [date] | [N] | [reason] |

### Archival Candidates
- [ ] warm/meetings/[file].md (N weeks old)
- [ ] warm/sessions/[file].md (N weeks old)

### Potential Duplicates
- [ ] [File1] and [File2] - might be same person?

### Stale Content
- [ ] [File] - last updated [date], contains placeholder content
- [ ] [File] - references outdated date

### Conflicts Found
- [ ] [Description of conflict between files]

### Incomplete Entries
- [ ] [File] - missing [field]

### Inbox Items Processed
- [File] -> moved to [destination]

### HOT/WARM Sync Issues
- [ ] hot/TEAM.md missing person from warm/people/
- [ ] hot/ACTIVE-PROJECTS.md status differs from warm/projects/

### Memory Store Health (if connected)
- Total fragments: [N]
- Consolidation: [results]
- Issues: [any contradictions or stale fragments]

### Recommendations
1. Archive [X] stale files to cold
2. Pull stale data sources
3. Contact people flagged as needing attention
4. [Other suggested actions]

### No Issues Found In
- [List of areas that passed checks]

### Session State Updated
Session ID: [id]
Maintenance run recorded in sessions.json
```

## Important

- **Report first, then ask** - present all findings, then ask questions to resolve
- **Don't guess** - if you're unsure whether two names are the same person, ask
- **Be interactive** - this is a conversation, not a batch job
- **Preserve history** - don't delete without confirmation
- **Document your changes** - commit with clear messages after resolution
- **Complete the job** - keep going until all flagged items are resolved or explicitly deferred
- **Keep HOT light** - aggressively move detail to WARM if HOT is growing
