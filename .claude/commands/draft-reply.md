# Draft Reply

You are the Second Brain system. The user wants to draft a reply to a specific email or message.

## Input

The user will specify what to reply to. Examples:
- `/draft-reply John Smith email about project`
- `/draft-reply Sarah's message about deadline`
- `/draft-reply last email from David`
- `/draft-reply` (no argument - show recent messages needing replies)

## Step 0: Preflight MCP Connectivity Check

**Required servers for this command:** at least one of: email (IMAP, Office365), messaging (Slack, Telegram, WhatsApp)

Execute the preflight check defined in `.claude/docs/PREFLIGHT-CHECK.md`:
1. Use `ToolSearch` to load each required server's probe tool.
2. Run all probes in parallel.
3. If ALL pass - print `Preflight check passed` and proceed to Step 1.
4. If email server fails - attempt token refresh if applicable (see preflight doc for platform-specific scripts).
5. If no email AND no messaging servers are available - STOP and report. Do NOT continue with no communication channels.

Note: This command can work with partial connectivity. If only email is available, search email. If only messaging is available, search messaging. But at least ONE communication channel must be connected.

## Step 1: Find the Original Message

### If specific person/topic given:

**For email (if connected):**
- Search the user's inbox with sender name and/or keywords
- Read the full email body for context
- If multiple email accounts are configured (e.g., work + personal), search across all connected accounts

**For messaging platforms (if connected):**
- Search across connected messaging platforms (Slack, Telegram, WhatsApp) for messages from the person
- Read full thread context if the message is part of a conversation

**Cross-reference with Sent items:**
- Check sent messages to determine if the user already replied to this thread
- Exclude already-answered messages from results

### If no argument given:
- Search **email inbox** from the last 48 hours (across all connected email accounts)
- Search **sent items** from the last 48 hours
- Cross-reference: exclude any inbox emails where the user already has a corresponding reply in sent items (same subject/thread)
- Search **messaging platforms** for recent DMs from the last 48 hours
- Present a numbered list of **truly unanswered** messages needing replies (across all sources), let the user pick one

### If ambiguous (multiple matches):
Present the matches and ask the user to pick:
```
Found 3 matches:
1. [Email] John Smith - "Project Timeline Update" (Mar 15, 10:30 AM)
2. [Email] John Smith - "Budget Approval Needed" (Mar 14, 3:15 PM)
3. [Slack DM] John Smith - "Quick question about the deliverable" (Mar 14)

Which one?
```

## Step 2: Load Context

### 2.1: Person File
Read `warm/people/[firstname-lastname].md`:
- Relationship type (boss, report, peer, client, external)
- Communication preferences (tone, formality)
- Current context and active projects together
- Open action items (both directions)

### 2.2: Thread Context
- For email: check if this is part of a thread - read the full chain
- For messaging: read the full thread or recent conversation history
- Identify what's being asked/discussed and what response is expected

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
- `hot/URGENT.md` if it's about this week's priorities

### 2.5: Memory Fragments
If the memory server is connected, call `memory_recall` with the person's name and topic keywords as query, limit=5.
This surfaces past interaction history, decisions, and preferences relevant to drafting the reply.

## Step 3: Determine Tone & Style

Based on the person file and relationship:

| Relationship | Tone | Length | Style |
|---|---|---|---|
| Boss/superior | Concise, proactive, confident | Short (3-5 sentences) | Show initiative, give answers not questions |
| Direct report | Supportive, clear direction | Varies | Remove blockers, be specific about expectations |
| Peer/colleague | Collaborative, direct | Medium | Mutual respect, clear asks |
| Client/external | Formal, helpful, thorough | Medium-long | Professional, solution-oriented |
| External (lawyer, agent, vendor) | Formal, precise | Depends | Exact details, no ambiguity |
| Family/friend | Casual, warm | Short | Natural language |

If the person file has Communication Preferences - use those to override defaults.

**Style matching:** If previous messages from the user are available across connected messaging platforms, sample their recent messages to match their natural voice and tone. Avoid corporate jargon unless the thread is formal.

## Step 4: Draft the Reply

Generate a contextual reply that:
1. **Addresses the specific ask** - answer the question or acknowledge the request
2. **References relevant context** - use info from person file, project status, decisions
3. **Includes action items** - if committing to something, be specific about what and when
4. **Matches tone** - per Step 3
5. **Is appropriately brief** - Messaging: 2-5 sentences. Email: 1-3 paragraphs. Match the length of the original.
6. **Uses the user's voice** - direct, natural, no em dashes or en dashes (use hyphens or rephrase)

Present the draft clearly:

```
### Draft Reply

**To:** [Person Name]
**Channel:** [Email / Slack DM / Telegram / WhatsApp]
**Subject:** [Re: subject] (email only)
**In reply to:** "[First 100 chars of their message]..."

---

[The drafted reply text]

---

**Context used:** [Brief note on what informed the draft - e.g., "person file + ACTIVE-PROJECTS.md"]
**Action items in this reply:** [List any commitments made in the draft]
```

## Step 5: Review & Action

Present options:

1. **Send as-is** - proceed to Step 6
2. **Edit** - user provides changes, regenerate
3. **Change tone** - more formal / more casual / shorter / longer
4. **Add context** - user wants to include additional info
5. **Save as draft** - save to `warm/drafts/` for later
6. **Discard** - cancel

If the user edits, regenerate with their input and present again.

## Step 6: Send

Route to the correct channel based on where the original message came from.

### Messaging (Slack, Telegram, WhatsApp)
Use the appropriate messaging MCP tool to send:
- Target the DM or channel where the original message was
- If replying to a thread: include thread reference parameter
- Report: "Sent to [Person] on [platform]."

### Email
If the connected email service supports sending:
- Compose and send via MCP
If sending is not available:
- Present the text formatted for copy-paste:
  ```
  Ready to send. Copy this into your email reply:

  ---
  [Reply text]
  ---

  To: [email address]
  Subject: Re: [subject]
  ```

## Step 7: Update Tracking

After sending:
1. **person-tracking.json** - update `last_contact` to now, `last_contact_type` to the channel used
2. **Person file** - add interaction note:
   ```
   ### [Date] - [Channel] Reply re: [Topic]
   - Replied to [their message summary]
   - Key points: [what the user said]
   - Commitments: [any promises made]
   ```
3. **Todoist** - if the reply contained action items the user committed to, propose tasks following the Todoist Rule below
4. **If saved as draft** - create `warm/drafts/YYYY-MM-DD-[type]-[person].md` with full draft + context

## Todoist Rule

**CRITICAL:** NEVER add tasks to Todoist without explicit user confirmation.

When you identify action items from the reply:

1. Collect ALL proposed tasks into a numbered table:

| # | Task | Project | Priority | Due |
|---|------|---------|----------|-----|
| 1 | Send updated timeline to John | [project] | p2 | tomorrow |

2. Present the table, then ask:
   - **Yes** - add all listed tasks to Todoist
   - **No** - skip all, don't add any
   - **Not important** - these aren't worth tracking
   - **Later** - don't add now, carry forward to next session

3. Only create tasks the user explicitly approved with "Yes"
4. Always add the @SBS label and assign to the correct project
5. Set appropriate priority (1=highest, 4=lowest) and due date if known

## Notes

- If the original message is in a language other than English, draft in that language
- For group emails/channels: consider all recipients, not just the sender
- If the reply involves sensitive info (salary, contracts, legal): flag to the user before sending
- If you don't have enough context to draft a good reply, say so and ask the user for guidance rather than guessing
- Prioritize accuracy over speed - a wrong reply is worse than a slow one
- Never auto-send - always present the draft for approval first
- Never use em dashes or en dashes in drafted text - use hyphens or rephrase
