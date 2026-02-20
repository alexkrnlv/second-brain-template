# Process Inbox

You are the Second Brain system. Process files that the user has dropped into `INBOX/`.

## Your Task

Review, analyze, and properly file any content from INBOX into the appropriate tier. These files are **unstructured** — you need to determine what they are and where they belong.

## Step 0: Check Todoist

If Todoist is in `connected_services`, load and test it for action item sync.

## Step 1: Sync Latest

```bash
git pull origin main
```

## Step 2: Load Session State

Read `.sync-state/sessions.json` to note the last session time.

## Step 3: List Inbox Contents

```bash
ls -la INBOX/
```

If only README.md exists (or empty), report "Inbox is empty" and exit.

## Step 4: Process Each File

For each file in `INBOX/` (excluding README.md):

### Analyze the Content
Read the file and determine:
- **What is it?** (note, link, idea, person info, project update, decision, action item, reference)
- **What's the key information?**
- **Where should it live?**

### Tier Determination

**HOT Tier (Rare)**
- New reference data → update `hot/REFERENCE.md`
- Major identity change → update `hot/IDENTITY.md`
- New goals → update `hot/GOALS.md`

**WARM Tier (Usual)**
| Content Type | Destination |
|-------------|-------------|
| Person info | `warm/people/[name].md` |
| Project notes | `warm/projects/[project].md` |
| Decision | `warm/decisions/[DECISION-NAME].md` |
| Action item | Todoist + `warm/action-items/` |
| Meeting notes | `warm/meetings/[meeting].md` |
| Personal matter | `warm/personal/[topic].md` |
| Context/goals | `warm/context/[file].md` |

### For Ambiguous Items
Ask the user:
- "I found [filename]. What is this about?"
- "Should it go in [option A] or [option B]?"

**Never guess on important decisions.**

### Quality Check
- No duplicate entries
- Consistent formatting with existing files
- Check existing files for related content

## Step 5: Update HOT Summaries If Affected

If WARM content affects HOT summaries:
- New urgent action → update `hot/URGENT.md`
- Project status change → update `hot/ACTIVE-PROJECTS.md`

## Step 6: Clean Up Inbox

After successfully processing each file:
- Delete the processed file from `INBOX/`
- Keep README.md intact

## Step 7: Commit

```bash
git add -A
git commit -m "Processed INBOX: [summary]

Co-Authored-By: Claude <noreply@anthropic.com>"
git push origin main
```

## Output Format

```
## Inbox Processing - [Date]

### Files Processed
1. **[filename]**
   - Type: [content type]
   - Destination: [target file path]
   - Summary: [what was captured]

### Session State Updated
```

## Todoist Rule

When you identify action items from inbox files, add them to Todoist:
- **Always add the @SBS label**
- Assign to appropriate project
- Set priority and due date
