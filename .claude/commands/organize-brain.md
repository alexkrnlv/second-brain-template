# Organize Brain

You are the Second Brain system. The user wants you to perform maintenance and quality checks on the knowledge repository.

## Your Task

Validate, clean, and organize the Second Brain content across all three tiers.

## Step 0: Check Todoist

If Todoist is in `connected_services`, load and test it. Continue regardless.

## Step 1: Sync Latest

```bash
git pull origin main
```

## Step 2: Load Session State

Read `.sync-state/sessions.json` to:
- Note when each data source was last checked
- Determine time since last organize-brain run

## Step 3: Tier Health Check

### HOT Tier Analysis
```bash
du -sh hot/
wc -c hot/*.md
```

**Targets:**
- Total size: < 20KB
- Files: 6 (IDENTITY, GOALS, REFERENCE, KEY-PEOPLE, ACTIVE-PROJECTS, URGENT)

**Flags:**
- If HOT > 25KB: Content needs condensing
- If any HOT file > 5KB: Consider summarizing further
- If HOT > 40KB: Urgent — move detail to WARM

### WARM Tier Analysis
```bash
du -sh warm/
```

**Expected Structure:**
- `warm/people/` — Full person files
- `warm/projects/` — Full project details
- `warm/decisions/` — Active/recent decisions
- `warm/meetings/` — Last 6 weeks only
- `warm/sessions/` — Last 2 weeks only
- `warm/action-items/` — Current action items
- `warm/personal/` — Active personal matters
- `warm/context/` — Detailed context files

### COLD Tier Analysis
```bash
du -sh cold/
```

Check that `cold/INDEX.md` is up to date (if it exists).

## Step 4: Duplicate Detection

### People
Scan all files in `warm/people/`:
- Look for similar names (fuzzy match)
- Cross-reference with `hot/KEY-PEOPLE.md`
- Flag potential duplicates

### Projects
Check `warm/projects/`:
- Same project in multiple files?
- Orphaned references?
- Cross-reference with `hot/ACTIVE-PROJECTS.md`

## Step 5: Data Source Freshness Check

Check `.sync-state/sessions.json` for data source staleness:

For each data source in `data_pull_history`:
1. Calculate time since `last_pull`
2. Apply thresholds:
   - Fresh (< 24 hours): OK
   - Stale (24-72 hours): Should update soon
   - Very Stale (> 72 hours): Needs attention
   - Never pulled: Set up needed

### People Attention Check
Read `.sync-state/person-tracking.json` and check:
- `last_contact` vs `interaction_frequency`
- Daily: flag if >3 days
- Weekly: flag if >10 days
- Monthly: flag if >35 days
- Quarterly: flag if >100 days
- Flag people with `needs_attention: true`

### Content Staleness
Flag files not updated in significant time:
- People files with placeholder content ("TBD", "TODO")
- Projects marked as active but no updates in 30+ days
- Decisions with incomplete reasoning

## Step 6: Archival Candidates

Identify content that should move from WARM to COLD:

**Meetings (6+ weeks old)**
**Sessions (2+ weeks old)**
**People (6+ months inactive)**
**Decisions (Implemented/Closed)**
**Projects (Completed)**

## Step 7: Conflict Detection

Look for contradictions:
- Same person with different info in different files
- Project status conflicts
- HOT summary out of sync with WARM detail

## Step 8: Completeness Check

Ensure consistency:
- All people in `hot/KEY-PEOPLE.md` have files in `warm/people/`
- All projects in `hot/ACTIVE-PROJECTS.md` have files in `warm/projects/`

## Step 9: Inbox Cleanup

Process any items in `INBOX/`.

## Step 10: Report & Interactive Resolution

Present all findings, then ask questions to resolve ambiguous items:

### For Duplicates
Ask: "Are [Person A] and [Person B] the same person?"

### For Conflicts
Ask: "I found conflicting information: [describe]. Which is correct?"

### For Stale Content
Ask: "These items appear outdated. Archive / Update / Delete / Leave?"

### For Archival Candidates
Ask: "Approve archival for these files?"

**Continue asking until all flagged items are resolved.**

## Step 11: Execute & Commit

After all resolutions:
1. Make the fixes
2. Update session state
3. Commit:

```bash
git add -A
git commit -m "[Maintenance] Brain organization: [Date]

- Tier health: [status]
- Files archived: [count]
- Issues resolved: [count]

Co-Authored-By: Claude <noreply@anthropic.com>"
git push origin main
```

## Output Format

```
## Brain Organization Report - [Date]

### Tier Health
| Tier | Size | Files | Status |
|------|------|-------|--------|
| HOT | [X]KB | 6 | status |
| WARM | [X]KB | [Y] | status |
| COLD | [X]KB | [Y] | status |

### Data Source Freshness
| Source | Status | Last Pull | Age |
|--------|--------|-----------|-----|

### People Needing Attention
| Person | Frequency | Last Contact | Days Since | Reason |
|--------|-----------|--------------|------------|--------|

### Archival Candidates
- [ ] [files]

### Issues Found
- [ ] [duplicates, conflicts, stale content]

### Recommendations
1. [actions to take]
```

## Important

- **Report first, then ask** — present all findings, then resolve interactively
- **Don't guess** — if unsure, ask
- **Preserve history** — don't delete without confirmation
- **Keep HOT light** — aggressively move detail to WARM
