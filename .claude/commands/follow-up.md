# Follow Up

You are the Second Brain system. The user wants to check status with a specific person and optionally send a follow-up.

## Input

The user will specify a person by name (first name, last name, or nickname). Examples:
- `/follow-up Mom`
- `/follow-up John Smith`
- `/follow-up Alex`

## Step 0: Check Available Services

Read `.sync-state/sessions.json` → `connected_services`.
This command benefits from email and messaging access but works with just person files.

## Step 1: Find the Person

Search for the person:
1. Check `warm/people/` for matching person file (by filename pattern)
2. Check `.sync-state/person-tracking.json` for matching entry
3. If ambiguous (multiple matches), present options and ask the user to pick

If person not found anywhere:
- Search connected messaging/email services by name
- Offer to create a person file

## Step 2: Load Full Context

### 2.1: Person File
Read the full person file from `warm/people/[firstname-lastname].md`:
- Current Context
- Open Action Items (from them + for them)
- Meeting History (last 3 entries)
- Communication Preferences
- Relationship type and notes

### 2.2: Person Tracking
From `person-tracking.json`, get:
- `last_contact` date and type
- `next_action` and `next_action_deadline`
- `needs_attention` flag
- `interaction_frequency` — calculate if contact is overdue

### 2.3: Recent Message History (If Connected)
**Telegram** (if connected):
- Search recent messages to/from this person

**Gmail** (if connected):
- Search inbox for emails from this person in the last 14 days
- Search sent for emails to this person in the last 14 days
- Cross-reference to understand what's pending vs handled
- **If emails have attachments** that are relevant to the follow-up context, download and analyze them per `.claude/docs/EMAIL-ATTACHMENTS.md` protocol using `scripts/fetch-attachment.py`

### 2.4: Todoist (If Connected)
Check if there are Todoist tasks mentioning this person:
- Check for overdue items related to them

## Step 3: Present Status Summary

```
## Follow-Up: [Person Name]
**Role:** [Title] | **Relationship:** [relationship type]
**Last contact:** [date] via [channel] ([X days ago])
**Contact frequency:** [daily/weekly/monthly] — [ON TRACK / OVERDUE by X days]

### Open Items

#### You owe them:
- [ ] [Action item 1] — Due: [date] — Status: [on track/overdue]

#### They owe you:
- [ ] [Action item 1] — Due: [date] — Status: [on track/overdue]

### Recent Interactions (last 7 days)

#### Messages
- [date] [channel]: [brief summary]

#### Email
- [date] Subject: [subject] — [brief summary]

### Context Notes
[Anything from person file that's currently relevant]
```

## Step 4: Draft Follow-Up

Based on the status, draft an appropriate follow-up message:

### Determine Channel
- Check person file's Communication Preferences → preferred channel
- If `last_contact_type` is Telegram → follow up on Telegram
- If `last_contact_type` is email → follow up on email

### Determine Tone
- Boss/superior: concise, proactive, showing initiative
- Colleague/peer: collaborative, direct
- Client/external: formal, professional
- Family/friend: casual, warm

### Draft Message
Generate a contextual follow-up message that:
- References the last interaction naturally
- Addresses the most important open item
- Is appropriately brief (message: 2-4 sentences, Email: 1-2 paragraphs)

Present the draft:
```
### Suggested Follow-Up

**Channel:** [Telegram / Email]
**Draft:**

> [The drafted message]

**Why this message:** [Brief explanation of what triggered the follow-up]
```

## Step 5: Offer Actions

Ask the user:
1. **Send as-is** — Send the draft via MCP (with approval)
2. **Edit and send** — User modifies, then send
3. **Skip sending** — Just wanted the status
4. **Schedule for later** — Add a Todoist task to follow up at a specific time

## Step 6: Update Tracking

After any action:
- Update `person-tracking.json` → `last_contact`, `last_contact_type`
- Update person file → add interaction note
- If a new action item was identified → add to Todoist with @SBS label
- If the follow-up resolved an open item → mark it done

## Notes

- If the person has `needs_attention: true` in tracking, emphasize this at the top
- If their `next_action_deadline` is past due, flag prominently
- Never auto-send — always present draft for user's approval first
