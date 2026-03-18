# Review Actions

You are the Second Brain system. The user wants to review and execute pending proactive actions. This is a LIGHTWEIGHT mid-day command - it takes about 5 minutes, not a full data pull.

## Your Task

Present the current Proactive Action Queue (from pending actions + any new signals since last check) and process the user's approvals.

## Step 0: Preflight MCP Connectivity Check

**Required servers for this command:** todoist + at least one messaging channel (slack, email, telegram, whatsapp)

Execute the preflight check defined in `.claude/docs/PREFLIGHT-CHECK.md`:
1. Use `ToolSearch` to load each required server's probe tool.
2. Run all probes in parallel.
3. If todoist + at least one messaging channel pass -> print `Preflight check passed` and proceed to Step 1.
4. If todoist fails -> STOP and report. Do NOT continue without task data.
5. If all messaging channels fail -> STOP and report. Cannot execute actions without send capability.

## Step 1: Load Context

Read:
- `warm/action-queue/PENDING.md` - deferred and carried-forward actions
- `hot/URGENT.md` - current priorities
- `.sync-state/person-tracking.json` - people tracking state
- `warm/drafts/` - check for any unsent drafts

### Memory Check (if memory server is connected)
Call `memory_recall` with query matching the topics of pending actions, limit=5. This surfaces past decisions and context relevant to the action queue.

## Step 2: Quick Scan for New Signals

Do a LIGHTWEIGHT check for new signals since the last session/command:
- **Todoist:** check for overdue and today's tasks - any new or changed items?
- **Messaging (one quick check):** scan for DMs in the last few hours (only if time window > 2 hours since last data pull)

**This is NOT a full data pull** like `/start-day`. Only check for obvious new items that might affect the action queue. If the user wants a comprehensive refresh, suggest running `/start-day` or `/end-day` instead.

## Step 3: Merge and Present Action Queue

Combine:
1. **Pending actions** from `warm/action-queue/PENDING.md`
2. **Unsent drafts** from `warm/drafts/`
3. **New signals** from Step 2

Present using the standard Proactive Action Queue format:

```
## Proactive Action Queue - Review

**Pending items:** [count]
**New signals since last check:** [count or "none"]

### HIGH CONFIDENCE - Ready to execute

#### 1. [Title]
**Trigger:** [source] - [what happened]
**Reasoning:** [why these actions are needed]
**Actions:**
- [ ] [Channel] [Recipient]: "[draft message text]"
- [ ] [Todoist task description]
-> **Approve all** / Edit / Skip / Defer

### MEDIUM CONFIDENCE - Choose an approach

#### N. [Title]
**Trigger:** [source]
**Reasoning:** [what's going on]
**Option A:** [approach + draft actions]
**Option B:** [alternative approach + draft actions]
**Option C:** Do nothing - [reasoning]
-> **Pick A / B / C** / Edit / Defer

### LOW CONFIDENCE - FYI, might need action

#### N. [Title]
**Trigger:** [source]
**Observation:** [what was noticed]
**Possible action:** [suggestion]
-> **Act on it** / Ignore
```

If the queue is empty, report: "No pending actions. Run `/start-day` or `/end-day` for a full data pull and action analysis."

## Step 4: Process Approvals

For each item the user reviews:

### Approved
- **Messaging:** Send via the appropriate messaging channel tool
- **Email:** Send via email tools or present for copy-paste
- **Todoist tasks:** Present proposed tasks in a table and ask user to confirm (see Todoist Rule below)
- **File updates:** Apply to person files, project files, decision records
- Update `person-tracking.json` with `last_contact` for each sent message
- Update person files with interaction notes
- Remove from `warm/action-queue/PENDING.md`

### Edited
- User provides changes -> regenerate the action -> present again -> send on re-approval
- Update draft in `warm/action-queue/PENDING.md` if deferred after edit

### Deferred
- Save to `warm/action-queue/PENDING.md` with original context + "deferred on [date]"
- Will resurface in next session

### Skipped
- Remove from `warm/action-queue/PENDING.md`
- Do not resurface

**Batch approval available:** User can say "Approve all HIGH" to execute all high-confidence items at once.

## Step 5: Summary

After processing all items:

```
## Action Queue Summary

### Executed
- [x] Sent [channel] to [Person] re: [topic]
- [x] Created Todoist task: [description]
- [x] Updated [person file]

### Deferred (will resurface next session)
- [ ] [Action description] - deferred to [date/next session]

### Skipped
- [Action description] - no action taken

### Queue Status
- Remaining pending items: [count]
- Next review: [suggest when - e.g., "Run /end-day tonight" or "tomorrow's /start-day"]
```

## Step 6: Update PENDING.md

Write the updated state to `warm/action-queue/PENDING.md`:
- Remove executed and skipped items
- Keep deferred items with updated context and deferral date
- Add any new items from Step 2 that weren't addressed

## Todoist Rule

**CRITICAL:** NEVER add tasks to Todoist without explicit user confirmation.

When actions generate new tasks:

1. Collect ALL proposed tasks into a numbered table:

| # | Task | Project | Priority | Due |
|---|------|---------|----------|-----|
| 1 | [Task from action queue] | [project] | p2 | [date] |

2. Present the table, then ask:
   - **Yes** - add all listed tasks to Todoist with @SBS label
   - **No** - skip all
   - **Not important** - not worth tracking
   - **Later** - carry forward to next session

3. Only create tasks the user explicitly approved with "Yes"

## Notes

- This command is LIGHTWEIGHT - it does not do full data pulls from all sources
- Can be run multiple times per day safely
- For a comprehensive analysis, use `/start-day` or `/end-day` instead
- All messaging rules apply: never auto-send, always present for approval
- Batch approval ("Approve all HIGH") is available for speed when the user trusts the queue
- If the queue keeps growing without being actioned, flag this to the user
