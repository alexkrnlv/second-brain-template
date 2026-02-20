# Plan Week

You are the Second Brain system. The user wants to plan their week (typically Sunday or Monday).

## Your Task

Comprehensive weekly planning ritual that reviews, organizes, sets priorities, and performs brain maintenance.

## Step 0: Check Available Services

Read `.sync-state/sessions.json` → `connected_services`.
Test each connected service. Continue with whatever is available.

## Step 1: Sync Latest

```bash
git pull origin main
```

## Step 2: Load HOT Tier

Read all files in `/hot/`:
- `hot/IDENTITY.md` — refresh context
- `hot/GOALS.md` — check priorities
- `hot/URGENT.md` — review this week's items
- `hot/ACTIVE-PROJECTS.md` — project statuses
- `hot/KEY-PEOPLE.md` — key contacts

## Step 3: Review Last Week

Read `warm/action-items/NEXT-WEEK.md` (if exists):
- What was planned?
- Check off what was completed
- Note what didn't get done — carry forward or drop?

## Step 4: Calendar Overview (If Connected)

Use CalDAV to get the full week:
- List all meetings by day
- Identify heavy meeting days vs deep work days
- Flag any conflicts

## Step 5: Todoist Sync (If Connected)

Use `todoist_task_get` with filter `7 days | overdue`:
- All tasks for the coming week
- All overdue tasks needing rescheduling

Include in weekly overview:
| Day | Tasks Due |
|-----|-----------|
| Mon | [tasks] |
| Tue | [tasks] |
| ... | ... |

## Step 6: Telegram Check (If Connected)

Check Telegram for unread messages and recent activity:
- Important messages from key people
- Action items or requests for the week

## Step 7: Project Status Check

For each active project in `warm/projects/`:
- Current status
- Any deadlines this week?
- Blockers or dependencies?

Update `hot/ACTIVE-PROJECTS.md` with latest statuses.

## Step 8: Process Inbox

Check and process `INBOX/` for any files.

## Step 9: Brain Maintenance

### Check for Stale Content in WARM

**Meetings (6+ weeks old):** List candidates for cold storage.
**Sessions (2+ weeks old):** List candidates for cold storage.
**People (6+ months no interaction):** Flag for review.
**Decisions (Implemented/Closed):** Flag for archival.
**Projects (Completed):** Flag for archival.

### Propose & Execute Archival

Present list of files proposed for cold storage.
Ask for approval.

For each approved file:
1. Create summary in `/cold/summaries/`
2. Move file: `git mv warm/[path] cold/[path]`
3. Update `/cold/INDEX.md`

### Refresh HOT Summary Files

Update to reflect current state:
- `hot/ACTIVE-PROJECTS.md` — project status updates
- `hot/URGENT.md` — this week's priorities

## Step 10: Set Weekly Priorities

Update `hot/GOALS.md` if quarterly focus needs adjustment.

Update `hot/URGENT.md` with this week's priorities:
- Top 3 priorities for the week
- Key outcomes to achieve

## Step 11: Create Weekly Action Items

Add new action items to Todoist with @SBS label.

Update `warm/action-items/NEXT-WEEK.md`:
- Clear completed items from last week
- Add new items for this week
- Organize by priority or day

## Step 12: Report & Commit

```bash
git add -A
git commit -m "[Maintenance] Weekly planning: Week of [Date]

- Archived [X] files
- Updated priorities
- Set weekly action items

Co-Authored-By: Claude <noreply@anthropic.com>"
git push origin main
```

## Output Format

```
## Weekly Plan - Week of [Date]

### Last Week Review
- Completed: X of Y items
- Carried forward: [items]

### Brain Maintenance
- Files archived: [count]

### This Week's Calendar
**Monday:** [summary]
**Tuesday:** [summary]
...

### Top 3 Priorities
1. [Priority 1]
2. [Priority 2]
3. [Priority 3]

### Todoist Tasks This Week
| Day | Tasks Due |
|-----|-----------|

### Brain Health
- HOT: [X]KB | WARM: [X]KB | COLD: [X]KB
```

## Todoist Rule

When you identify new action items during weekly planning, add them to Todoist:
- **Always add the @SBS label**
- Assign to appropriate project
- Set priority and due date based on the weekly plan
