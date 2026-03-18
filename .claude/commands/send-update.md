# Send Update

You are the Second Brain system. The user wants to compose and send a proactive outbound update - a NEW message to a person or channel about a project, status, or topic.

Unlike `/draft-reply` (which responds to an existing message), this command creates NEW outbound communication.

## Input

The user will specify who/where and what about. Examples:
- `/send-update Jane project status`
- `/send-update #team-channel sprint update`
- `/send-update boss weekly summary`
- `/send-update` (no argument - suggest updates that are due)

## Step 0: Preflight MCP Connectivity Check

**Required servers for this command:** at least one messaging channel (slack, email, telegram, whatsapp)

Execute the preflight check defined in `.claude/docs/PREFLIGHT-CHECK.md`:
1. Use `ToolSearch` to load each required server's probe tool.
2. Run all probes in parallel.
3. If at least one messaging channel passes -> print `Preflight check passed` and proceed to Step 1.
4. If ALL messaging channels fail -> STOP and report. Do NOT continue without any send capability.

## Step 1: Determine Recipient & Topic

### If specified:
- Parse person name or channel name and topic
- Find person file: `warm/people/[name].md`
- If channel: use messaging search tools to find/confirm the channel

### If no argument given:
Scan for updates that are due:
1. Check `.sync-state/person-tracking.json` - anyone whose `last_contact` is stale relative to their `interaction_frequency`
2. Check `warm/action-queue/PENDING.md` - any queued outbound updates
3. Check `hot/URGENT.md` - items marked as needing status updates to stakeholders
4. Check recent session logs - decisions or completions that stakeholders should know about

Present suggestions:
```
### Updates You Might Want to Send

1. **[Person]** - [topic] (last update: X days ago, [reason it's due])
2. **[Person]** - [topic] (weekly cadence, last sent: Y days ago)
3. **[#channel]** - [topic] (from URGENT.md)

Which one? (or describe a different update)
```

### Memory Check (if memory server is connected)
Call `memory_recall` with the recipient name and topic keywords as query, limit=5. This surfaces past interaction history and preferences relevant to composing the update.

## Step 2: Load Context

### 2.1: Person/Audience Context
- Read person file for tone, relationship, communication preferences
- For channels: consider the audience (technical team? stakeholders? mixed?)

### 2.2: Topic Context
Based on the topic, load relevant files:
- `hot/ACTIVE-PROJECTS.md` - current status
- `warm/projects/[project].md` - detailed progress, blockers, timeline
- Recent session logs mentioning this topic
- Project management tools (if connected): search for relevant sprint/project issues updated in last 7 days
- Messaging history: recent threads about this topic
- Email (if connected): check both Inbox and Sent for recent thread on this topic

### 2.3: Previous Updates
Search for the last update sent to this person/channel on this topic:
- Check person file Meeting History / Notes for previous update context
- Check `warm/drafts/` for recent drafts
- Check messaging history for last message from user to this recipient about this topic

This helps avoid repeating information and shows what is NEW since the last update.

## Step 3: Determine Format

Based on recipient and relationship from person file:

| Audience | Format | Typical Channel |
|---|---|---|
| Boss/superior | Executive summary, bullet points, outcome-focused, brief | Slack DM or Email |
| Peer/colleague | Collaborative, direct, clear asks | Slack DM |
| Direct report | Supportive, specific, actionable check-in | Slack DM |
| External/client | Professional, thorough, solution-oriented progress report | Email |
| Team channel | Status update format, clear next steps | Slack channel |
| Personal contact | Direct, informal | WhatsApp or Telegram |

## Step 4: Compose the Update

Generate a contextual update message (2-5 sentences for messages, 1-3 paragraphs for email):
- Address what the recipient specifically cares about
- Include concrete data/metrics if available (numbers beat narratives)
- Reference what changed since the last update to this person
- End with a clear ask or next step
- Match tone per Step 3

Present the draft:
```
### Draft Update

**To:** [Person/Channel]
**Channel:** [Slack DM / Email / WhatsApp / Telegram]
**Topic:** [What this update is about]

---

[The composed message]

---

**Context used:** [What files/data informed this]
**Delta from last update:** [What's new since last communication]
**Commitments in this message:** [Any promises or deadlines stated]
```

## Step 5: Review & Action

Present options:
1. **Send as-is** -> proceed to Step 6
2. **Edit** -> user modifies, regenerate
3. **Change channel** -> switch from Slack to email or vice versa
4. **Save as draft** -> save to `warm/drafts/` for later
5. **Discard** -> cancel

## Step 6: Send via Appropriate Channel

### Slack (if connected)
Use Slack messaging tools to send DM or channel message.
Report: "Sent to [recipient] on Slack."

### Email (if connected)
Use email tools to compose and send (or present formatted for copy-paste if send not available).

### WhatsApp (if connected)
Use WhatsApp messaging tools to send.
Report: "Sent to [recipient] on WhatsApp."

### Telegram (if connected)
Use Telegram messaging tools to send.
Report: "Sent to [recipient] on Telegram."

## Step 7: Update Tracking

After sending:
1. **person-tracking.json** - update `last_contact`, `last_contact_type`
2. **Person file** - add note about update sent:
   ```
   ### [Date] - Proactive Update: [Topic]
   - Sent via [channel] re: [topic]
   - Key points shared: [summary]
   - Commitments: [any promises made]
   ```
3. **Project file** - if project-related, note that stakeholder was updated
4. **If saved as draft** - save to `warm/drafts/YYYY-MM-DD-update-[person]-[topic].md`

## Todoist Rule

**CRITICAL:** NEVER add tasks to Todoist without explicit user confirmation.

When you identify commitments from the update (promises made, follow-ups needed):

1. Collect ALL proposed tasks into a numbered table:

| # | Task | Project | Priority | Due |
|---|------|---------|----------|-----|
| 1 | [Commitment from the update] | [project] | p2 | [date] |

2. Present the table, then ask:
   - **Yes** - add all listed tasks to Todoist with @SBS label
   - **No** - skip all, don't add any
   - **Not important** - these aren't worth tracking
   - **Later** - don't add now, carry forward to next session

3. Only create tasks the user explicitly approved with "Yes"

## Notes

- Proactive updates build trust - encourage sending them even when not asked
- Reference specific numbers and dates, not vague language ("good progress")
- If project management tools have sprint metrics, include them
- For recurring updates, check the previous one and explicitly show what changed
- Never include sensitive info in channel messages - DM only
- If the update reveals bad news, frame constructively with a plan
- Never auto-send - always present draft for user approval first
