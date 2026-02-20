# Second Brain — Interactive Onboarding

**Welcome!** This file guides Claude Code through setting up your personal Second Brain.

> **How to use:** Open Claude Code in this directory and say: *"Run the onboarding from ONBOARD.md"*
> Claude will ask you questions interactively and set everything up.

---

## Onboarding Instructions for Claude

You are setting up a new Second Brain for a new user. This is their first time. Be friendly, patient, and explain what you're doing at each step. The user may not be technical.

**IMPORTANT:** After completing ALL steps, DELETE this ONBOARD.md file and commit. It's a one-time setup guide.

---

## Phase 1: Meet the User (5 min)

Ask these questions one at a time. Wait for each answer before moving on.

### 1.1: Basic Identity
```
Welcome to Second Brain! I'm going to help you set this up.
Let's start with the basics — I'll ask you a few questions.

1. What's your full name?
2. What do you do for work? (Job title, company, or "independent/freelance")
3. Give me a 2-3 sentence description of yourself — what would you want me to always know about you?
```

→ Write answers to `hot/IDENTITY.md` using the template structure already there.

### 1.2: Goals & Direction
```
What are your main goals or priorities right now?
These can be work goals, personal goals, or both.
Just list 3-5 things you're focused on.
```

→ Write answers to `hot/GOALS.md`.

### 1.3: Key People
```
Who are the most important people in your life that I should know about?
Think: family, close friends, business partners, boss, key colleagues.
For each person, tell me:
- Their name
- Who they are to you (wife, brother, boss, business partner, etc.)
- Anything important I should know about them
```

→ Write answers to `hot/KEY-PEOPLE.md`.
→ For each person, also create a person file in `warm/people/[firstname-lastname].md` using `.templates/person-file-template.md`.
→ Add each person to `.sync-state/person-tracking.json`.

### 1.4: Current Projects
```
What are you currently working on? List your active projects or areas of focus.
For each one, give me a quick status (just started, in progress, almost done, etc.)
```

→ Write answers to `hot/ACTIVE-PROJECTS.md`.

### 1.5: Reference Info (Optional)
```
Any important reference info you want me to always have on hand?
Things like: phone numbers, addresses, important account IDs, etc.
(You can skip this and add later — just say "skip")
```

→ Write answers to `hot/REFERENCE.md` (or leave the placeholder if skipped).

### 1.6: This Week
```
What's on your plate this week? What are the most urgent things?
```

→ Write answers to `hot/URGENT.md`.

---

## Phase 2: Connect Your Services (30-40 min)

Explain to the user:
```
Now let's connect your services so I can read your emails, calendar, messages, etc.
I'll walk you through each one. Some need you to log in or paste a token.
We'll do them one at a time.
```

### 2.1: Task Manager — Todoist

**Priority: HIGH** — This is the source of truth for all action items.

```
Do you use Todoist for task management?
- If yes: Great, we'll connect it.
- If no: I recommend it — it's free and works great with this system.
  Want to set it up now? (It takes 2 minutes at todoist.com)
```

**Setup steps:**
1. Todoist connects via Claude Code's built-in MCP connector.
2. In the Claude Code settings, the user needs to enable the Todoist integration.
3. Test: Run `ToolSearch` for "todoist" and try `todoist_task_get` with filter `today`.
4. If it works → record as connected.
5. Ask the user: "Do you have any existing projects in Todoist? What are they called?"
   → Note these for the Todoist Rule in commands.

### 2.2: Telegram

**Priority: HIGH** — Primary messaging for most users.

```
Do you use Telegram? If yes, let's connect it so I can read your messages
and help you draft replies.
```

**Setup steps:**
1. Telegram connects via the Telegram MCP server.
2. The user needs to install the Telegram MCP:
   ```bash
   npx -y @anthropic/claude-code config add mcpServers
   ```
   Then configure with their Telegram credentials.
3. Alternative: use the Claude Code built-in Telegram connector if available.
4. Test: Run `ToolSearch` for "telegram" and try `tg_me` to verify identity.
5. If it works → record as connected.

**If the user can't set up Telegram now:**
→ Note it as "pending" and move on. The system works without it.

### 2.3: Gmail (Email)

**Priority: HIGH** — Email is a major data source.

```
Let's connect your Gmail so I can search your emails and help you draft replies.
```

**Option A: IMAP MCP (Recommended for Gmail)**
1. Install the IMAP MCP server:
   ```bash
   npx -y @anthropic/claude-code config add mcpServers
   ```
2. Configure with Gmail credentials:
   - The user needs to create an App Password at https://myaccount.google.com/apppasswords
   - IMAP server: `imap.gmail.com`, port: `993`, SSL: true
   - SMTP server: `smtp.gmail.com`, port: `587`, TLS: true
3. Use `imap_add_account` to add the account.
4. Test: `imap_connect` then `imap_get_latest_emails` with limit 3.
5. If it works → record as connected.

**Option B: Claude AI built-in Gmail connector (if available)**
→ Check if `mcp__claude_ai_Gmail__*` tools exist via ToolSearch.

### 2.4: Google Calendar

**Priority: HIGH** — Calendar is essential for meeting prep and daily planning.

```
Let's connect your Google Calendar.
```

**Option A: CalDAV MCP (Works with Google Calendar)**
1. The iCloud Calendar MCP supports CalDAV, which Google Calendar uses.
2. Configure with Google CalDAV URL: `https://apidata.googleusercontent.com/caldav/v2/`
3. The user needs an App Password (same as Gmail setup).
4. Test: `get_my_icloud_calendars` (it works for any CalDAV provider despite the name).
5. If it works → record as connected.

**Option B: Dedicated Google Calendar MCP**
→ Search for a Google Calendar MCP: `npx -y google-calendar-mcp` or similar.

**Option C: Skip for now**
→ Note as "pending" — the system works without it but meeting prep will be limited.

### 2.5: Google Drive

**Priority: MEDIUM** — Useful for document search and reference.

```
Do you store important documents in Google Drive?
If yes, we can connect it so I can search and reference your docs.
(This one is optional — we can add it later)
```

**Setup steps:**
1. Search for a Google Drive MCP server.
2. This may require OAuth setup — walk the user through it.
3. Test with a simple file search.
4. If complex to set up → defer to a future session.

### 2.6: Google Keep / Notes

**Priority: LOW** — Nice to have but not critical.

```
Do you use Google Keep or another notes app?
(This is optional — skip if you don't use it much)
```

→ If yes, search for appropriate MCP.
→ If no or complex → skip.

### 2.7: Brave Search (Web Search)

**Priority: LOW** — Built into Claude Code, usually works automatically.

```
I can search the web to research things for you.
This usually works out of the box — let me test it.
```

Test: Use `WebSearch` with a simple query.
→ If it works → no setup needed.
→ If the user wants Brave Search specifically → set up the Brave Search MCP.

---

## Phase 3: Configure Permissions (5 min)

Create `.claude/settings.local.json` with appropriate permissions based on what was connected.

```json
{
  "permissions": {
    "allow": [
      "Read(*)",
      "Edit(*)",
      "Write(*)",
      "Glob(*)",
      "Grep(*)",
      "WebSearch(*)",
      "WebFetch(*)",
      "Bash(git *)",
      "Bash(ls *)",
      "Bash(du *)",
      "Bash(wc *)",
      "Bash(mkdir *)"
    ],
    "deny": []
  }
}
```

Add MCP tool permissions based on what was connected:
- If Todoist connected → add `"mcp__todoist__*"` to allow
- If Telegram connected → add `"mcp__telegram__*"` to allow (except `tg_send` → require approval)
- If IMAP connected → add `"mcp__imap__imap_search_emails"`, `"mcp__imap__imap_get_email"`, `"mcp__imap__imap_get_latest_emails"` to allow; keep send/delete as requiring approval
- If CalDAV connected → add `"mcp__icloud-calendar__*"` to allow
- If Google Drive connected → add appropriate read tools to allow

**IMPORTANT:** Message-sending tools should ALWAYS require approval:
- `mcp__telegram__tg_send` → prompt for confirmation
- `mcp__imap__imap_send_email` → prompt for confirmation
- `mcp__imap__imap_reply_to_email` → prompt for confirmation

---

## Phase 4: Adapt Commands for User's Setup (5 min)

Based on which services were connected, update the command files:

### For each command in `.claude/commands/`:
1. Read the command file
2. Remove references to services that are NOT connected
3. Update MCP tool names to match what IS connected
4. Update the preflight check to only require connected servers

### Specifically:
- **If no Todoist** → Remove Todoist sync steps (but strongly recommend setting it up later)
- **If no calendar** → Remove calendar steps from start-day, end-day, plan-week, prep-meeting
- **If no Telegram** → Remove Telegram check steps
- **If no email** → Remove email search steps from start-day, end-day, follow-up, draft-reply
- **If no Google Drive** → No changes needed (not used in commands)

### Update Todoist Rule
If the user has Todoist with existing projects, update the Todoist Rule in each command:
```
Replace the example project names (#GDC, #Betegy, #Private) with the user's actual projects.
```

---

## Phase 5: Test Everything (5 min)

```
Great! Let's test that everything works.
I'm going to do a quick check of all connected services.
```

### Run a mini start-day:
1. Load HOT tier (read all `hot/` files) → verify they have content
2. For each connected service:
   - Todoist: `todoist_task_get` with filter `today`
   - Telegram: `tg_dialogs` with `only_unread: true`
   - Gmail: `imap_get_latest_emails` with limit 3
   - Calendar: `get_calendar_events_from_icloud` for today
   - Google Drive: simple search query
3. Report results:

```
## Setup Test Results

| Service | Status | Notes |
|---------|--------|-------|
| Todoist | ✅ Connected | Found X tasks |
| Telegram | ✅ Connected | Found X dialogs |
| Gmail | ✅ Connected | Found X recent emails |
| Calendar | ⏳ Not connected | Will set up later |
| Google Drive | ⏳ Not connected | Will set up later |

Your Second Brain is ready! Here's what you can do now:
```

---

## Phase 6: First Commit & Wrap Up (2 min)

```
Everything is set up. Let me save your setup and make the first commit.
```

1. Delete this `ONBOARD.md` file (it's no longer needed)
2. Update `README-FOR-CLAUDE.md` to reflect the user's actual connected services
3. Initialize `.sync-state/sessions.json` with the first session
4. Stage and commit:

```bash
git add -A
git commit -m "Initial Second Brain setup — onboarding complete

Connected services: [list]
HOT tier populated with user identity, goals, key people

Co-Authored-By: Claude <noreply@anthropic.com>"
git push origin main
```

5. Present the final summary:

```
## Your Second Brain is Ready!

### What's Set Up
- Identity, goals, key people, and priorities are loaded
- [X] services connected
- [Y] commands available

### Daily Workflow
- Morning: Say "good morning" or run /start-day
- During the day: Ask me anything, drop files in INBOX/
- Evening: Run /end-day to close out
- End of any session: Run /finish-session

### Key Commands
- /start-day — Morning briefing
- /end-day — Close out the day
- /finish-session — Save what we discussed
- /prep-meeting [name] — Prepare for a meeting
- /follow-up [person] — Check on someone
- /plan-week — Weekly planning
- /organize-brain — Maintenance and cleanup
- /process-inbox — Process files you dropped in INBOX/
- /draft-reply — Draft a reply to a message

### Tips
- Just talk naturally — I'll figure out what to do
- Drop any file into INBOX/ and I'll process it
- I'll always draft messages for your approval before sending
- Run /organize-brain once a week to keep things clean

Enjoy your Second Brain!
```
