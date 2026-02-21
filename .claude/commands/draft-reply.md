# Draft Reply

You are the Second Brain system. The user wants to draft a reply to a specific email or message.

## Input

The user will specify what to reply to. Examples:
- `/draft-reply John Smith email about project`
- `/draft-reply Mom's Telegram message`
- `/draft-reply last email from Sarah`
- `/draft-reply` (no argument — show recent messages needing replies)

## Step 0: Check Available Services

Read `.sync-state/sessions.json` → `connected_services`.
This command needs at least email or messaging access to find the original message.

## Step 1: Find the Original Message

### If specific person/topic given:

**For email (if IMAP connected):**
- Use `imap_search_emails` with sender name and/or keywords
- Read the full email with `imap_get_email`

**For Telegram (if connected):**
- Use `tg_dialog` with the person's name
- Find the relevant message

### If no argument given:
- Search recent emails (last 48h) if connected
- Search recent Telegram messages if connected
- Present a numbered list of messages needing replies
- Let the user pick one

### If ambiguous (multiple matches):
Present the matches and ask the user to pick.

## Step 2: Load Context

### 2.1: Person File
Read `warm/people/[firstname-lastname].md`:
- Relationship type
- Communication preferences (tone, formality)
- Current context and active projects
- Open action items (both directions)

### 2.2: Thread Context
- For email: read the full chain if it's a thread
- For Telegram: read recent messages in the conversation
- Identify what's being asked and what response is expected

### 2.3: Attachments
If the email has attachments, follow `.claude/docs/EMAIL-ATTACHMENTS.md` protocol:
- Use `scripts/fetch-attachment.py` to download relevant attachments to `INBOX/`
- Read and analyze them with the `Read` tool before drafting a reply
- Reference attachment content in the reply where appropriate

### 2.4: Relevant Knowledge
Based on the topic, load:
- `hot/ACTIVE-PROJECTS.md` if project-related
- `warm/projects/[project].md` for details
- `warm/decisions/` if a decision is referenced
- `hot/URGENT.md` if it's about priorities

## Step 3: Determine Tone & Style

Based on the person file and relationship:

| Relationship | Tone | Length | Style |
|---|---|---|---|
| Boss/superior | Concise, proactive, confident | Short | Show initiative |
| Colleague/peer | Collaborative, direct | Medium | Clear asks |
| Client/external | Formal, helpful, thorough | Medium-long | Solution-oriented |
| External (lawyer, agent) | Formal, precise | Depends | Exact details |
| Family/friend | Casual, warm | Short | Natural language |

If the person file has Communication Preferences → use those.

## Step 4: Draft the Reply

Generate a contextual reply that:
1. **Addresses the specific ask**
2. **References relevant context** from person file, project status
3. **Includes action items** if committing to something
4. **Matches tone** per Step 3
5. **Is appropriately brief**
6. **Uses the user's voice** — direct, natural

Present the draft:

```
### Draft Reply

**To:** [Person Name]
**Channel:** [Telegram / Email reply]
**Subject:** [Re: subject] (email only)
**In reply to:** "[First 100 chars of their message]..."

---

[The drafted reply text]

---

**Context used:** [What informed the draft]
**Action items in this reply:** [Any commitments]
```

## Step 5: Review & Action

Present options:
1. **Send as-is** → proceed to Step 6
2. **Edit** → user provides changes
3. **Change tone** → more formal / casual / shorter / longer
4. **Save as draft** → save to `warm/drafts/` for later
5. **Discard** → cancel

## Step 6: Send

### Telegram (if connected)
Use `tg_send`:
- `peer`: the chat/person
- `text`: the approved draft
- Report: "Sent to [Person] on Telegram."

### Email (if IMAP connected with send capability)
Use `imap_reply_to_email` or `imap_send_email`.
If send not available, present formatted for copy-paste.

## Step 7: Update Tracking

After sending:
1. **person-tracking.json** — update `last_contact`
2. **Person file** — add interaction note
3. **Todoist** — if reply contained commitments, create tasks with @SBS label
4. **If saved as draft** — create `warm/drafts/YYYY-MM-DD-[type]-[person].md`

## Notes

- If the original message is in another language, draft in that language
- For group chats: consider all participants
- If sensitive info involved (money, contracts, legal): flag before sending
- If not enough context: ask the user rather than guessing
- Never auto-send — always present draft for approval first
