# Second Brain — Interactive Onboarding

**Welcome!** This file guides Claude Code through setting up your personal Second Brain.

> **How to use:** Open Claude Code in this directory and say: *"Run the onboarding from ONBOARD.md"*
> Claude will ask you questions interactively and set everything up.

---

## Onboarding Instructions for Claude

You are setting up a new Second Brain for a new user. This is their first time using Claude Code and possibly their first time using a terminal. Be friendly, patient, and explain what you're doing at each step in plain language. Avoid jargon.

**IMPORTANT:** After completing ALL phases, DELETE this ONBOARD.md file and commit. It's a one-time setup guide.

---

## Phase 0: Prerequisites Check (15-20 min)

Before we can do anything, we need to make sure the right tools are installed on this Mac. Walk the user through each step. If something is already installed, skip it.

### 0.1: Open Terminal

If the user is not already in a terminal, guide them:
```
First, let's open Terminal. You can find it by:
- Press Cmd + Space (Spotlight), type "Terminal", press Enter
- Or go to Applications → Utilities → Terminal

This is where we'll run commands. Don't worry — I'll tell you exactly what to type.
```

### 0.2: Install Homebrew (Mac package manager)

Check if Homebrew is installed:
```bash
which brew
```

If NOT installed, tell the user:
```
We need to install Homebrew first — it's a tool that makes installing other software easy on Mac.

Copy and paste this entire command into Terminal and press Enter:
```
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```
```
It will ask for your Mac password (the one you use to log in).
When you type the password, you won't see any characters — that's normal, just type it and press Enter.
This might take a few minutes. Wait until you see your command prompt again.
```

After installation, Homebrew may print instructions about adding it to your PATH. If it does, guide the user to run those commands.

Verify:
```bash
brew --version
```

### 0.3: Install Node.js

Check if Node.js is installed:
```bash
node --version
```

If NOT installed:
```bash
brew install node
```

Verify:
```bash
node --version
npm --version
```
Both should print version numbers.

### 0.4: Install Git (usually pre-installed on Mac)

Check:
```bash
git --version
```

If NOT installed (rare on Mac):
```bash
brew install git
```

### 0.5: GitHub Account

Ask the user:
```
Do you have a GitHub account?
- If yes: Great, we'll use it.
- If no: You'll need one to save your Second Brain and access it from other devices.
  Go to https://github.com/join and create a free account.
  Pick a username, use your email, set a password. Come back when you're done.
```

Once they have an account, set up Git identity:
```bash
git config --global user.name "Their Full Name"
git config --global user.email "their-email@example.com"
```

### 0.6: GitHub CLI (gh)

Check if installed:
```bash
gh --version
```

If NOT installed:
```bash
brew install gh
```

Then authenticate:
```
Now let's log into GitHub from the terminal. Run this command:
```
```bash
gh auth login
```
```
It will ask you some questions:
- "What account do you want to log into?" → Choose "GitHub.com"
- "What is your preferred protocol?" → Choose "HTTPS"
- "Authenticate Git with your GitHub credentials?" → Yes
- "How would you like to authenticate?" → Choose "Login with a web browser"
- It will give you a code — copy it, then press Enter
- A browser window will open — paste the code there and click "Authorize"

Once done, you should see "Logged in as [your-username]".
```

### 0.7: Create Their Own Repo from Template

```
Now let's create your personal Second Brain repository.
This will be YOUR private copy — nobody else can see it.
```

```bash
gh repo create second-brain --template alexkrnlv/second-brain-template --private --clone
cd second-brain
```

Verify:
```bash
ls
```
Should show: `INBOX/  ONBOARD.md  README-FOR-CLAUDE.md  README.md  cold/  hot/  scripts/  warm/`

### 0.8: Install Claude Code

Check if Claude Code is installed:
```bash
claude --version
```

If NOT installed:
```bash
npm install -g @anthropic/claude-code
```

Then the user needs to authenticate:
```
Now let's log into Claude. Run:
```
```bash
claude
```
```
It will ask you to log in with your Anthropic account.
- If you have one: log in
- If you don't: you'll need to create one at https://console.anthropic.com
  (Claude Code requires a paid plan — Pro or Team)

Follow the prompts to authenticate. Once logged in, you're ready to go.
```

### 0.9: Install VS Code (Optional but Recommended)

```
Do you want to use VS Code as your editor? It works nicely with Claude Code.
- If yes: Download it from https://code.visualstudio.com
- If you already have it: Great, you can open this folder with: code .
- If you prefer to just use Terminal: That's fine too, we'll continue here.
```

---

## Phase 1: Meet the User (5-10 min)

Now we're inside Claude Code in the second-brain directory. Ask these questions one at a time. Wait for each answer before moving on. Be warm and conversational.

### 1.1: Basic Identity
```
Welcome to your Second Brain! I'm going to be your AI assistant — I'll remember
everything, track your tasks, prep you for meetings, and help you stay on top of things.

Let's start with the basics so I know who I'm working with.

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

## Phase 2: Discover All Services (5 min)

Before connecting anything, first find out what the user actually uses. Ask this as ONE big question:

```
Before we start connecting your apps, let me find out what you use.
For each category, just tell me what you use (or "nothing"):

MESSAGING:
- Telegram?
- WhatsApp?
- Signal?
- Facebook Messenger?
- iMessage?
- Viber?
- Other?

EMAIL:
- Gmail?
- Outlook/Hotmail?
- Yahoo?
- iCloud Mail?
- Other?

CALENDAR:
- Google Calendar?
- Apple Calendar (iCloud)?
- Outlook Calendar?
- Other?

TASKS / TO-DO LISTS:
- Todoist?
- Apple Reminders?
- Google Tasks?
- Notion?
- TickTick?
- Trello?
- Asana?
- Other?

DOCUMENTS & NOTES:
- Google Drive / Docs?
- Notion?
- Apple Notes?
- Obsidian?
- Evernote?
- OneNote?
- Other?

MEETINGS & CALLS:
- Do you record meetings or calls? If yes, what do you use?
  Examples: Fireflies.ai, Otter.ai, Grain, Fathom, tl;dv, Rev, Krisp,
  or just your phone's built-in recorder?
- Zoom?
- Google Meet?
- Microsoft Teams?

PROJECT MANAGEMENT (if any):
- Jira?
- Linear?
- GitHub Issues?
- Notion?
- Monday.com?
- ClickUp?
- Basecamp?

SOCIAL & OTHER:
- LinkedIn (do you use it actively)?
- Twitter/X?
- Reddit?
- Any other tools you use daily?
```

→ Record ALL answers in a temporary note (don't commit yet).
→ Categorize each tool as: **can connect now** / **can connect later** / **no MCP available**.

### How to Determine Connectability

**Likely connectable now (built-in Claude AI MCP connectors):**
- Todoist, Telegram, Slack, Google services (via IMAP/CalDAV)

**Connectable with setup (community/third-party MCP servers):**
- Search npm/GitHub for `[service-name]-mcp` or `mcp-[service-name]`
- Fireflies.ai → `fireflies` MCP (needs API key from https://app.fireflies.ai/integrations)
- Otter.ai → check for MCP availability
- WhatsApp → check for `whatsapp-mcp` (may exist via WhatsApp Web bridge)
- Signal → check for `signal-mcp`
- Notion → check for `notion-mcp`
- Linear → check for `linear-mcp`
- Others → do a quick web search: `"[service] MCP server claude"` to check availability

**Not connectable / manual only:**
- Some services have no MCP integration yet
- For these, tell the user: "I can't connect to [X] directly, but you can always drop files or screenshots into INBOX/ and I'll process them."

### Present the Integration Plan

After gathering all answers, present:
```
Here's what I can set up for you:

CONNECTING NOW:
- [Service 1] — [why it's useful]
- [Service 2] — [why it's useful]

CAN ADD LATER:
- [Service 3] — [brief note on what's needed]

NOT AVAILABLE YET:
- [Service 4] — you can use INBOX/ to share info from this manually

Let's start connecting the ones we can do now.
```

---

## Phase 3: Connect Services (20-30 min)

Work through each connectable service in priority order. For each service:
1. Explain what it does ("This lets me read your emails and help you draft replies")
2. Walk through setup step by step
3. Test the connection
4. Record result

### Priority Order
1. **Task Manager** (Todoist recommended — or whatever they use)
2. **Primary Messaging** (Telegram, WhatsApp, Signal — whatever they use most)
3. **Email** (Gmail, Outlook, etc.)
4. **Calendar** (Google, Apple, etc.)
5. **Meeting Recording** (Fireflies, Otter, etc. — if they use one)
6. **Documents** (Google Drive, Notion, etc.)
7. **Everything else**

### Service: Todoist

**Priority: HIGH** — This is the source of truth for all action items.

```
Do you use Todoist for task management?
- If yes: Great, we'll connect it.
- If no: I recommend it — it's free and works great with this system.
  Want to set it up now? (It takes 2 minutes at todoist.com)
  If you prefer [their tool], we can try connecting that instead.
```

**Setup steps:**
1. Todoist connects via Claude Code's built-in MCP connector.
2. Check if already available: `ToolSearch` for "todoist".
3. If not available, guide the user to enable it in Claude Code settings.
4. Test: `todoist_task_get` with filter `today`.
5. If it works → record as connected in `.sync-state/sessions.json` → `connected_services`.
6. Ask: "Do you have any existing projects in Todoist? What are they called?"
   → Note these for the Todoist Rule in commands.

**If they use a different task manager:**
- Apple Reminders → check for MCP availability
- Google Tasks → check for MCP
- Notion → check for Notion MCP
- TickTick → check for MCP
- If no MCP exists → recommend Todoist as a companion tool: "You can keep using [X] for daily tasks, and we'll use Todoist specifically for tracking action items from your Second Brain."

### Service: Telegram

```
Let's connect Telegram so I can read your messages and help you draft replies.
```

**Setup steps:**
1. Check if Telegram MCP is available: `ToolSearch` for "telegram".
2. If available as built-in Claude AI connector → test with `tg_me`.
3. If needs manual setup:
   - Search for the best available Telegram MCP server
   - Guide the user through installation and authentication
4. Test: `tg_dialogs` → should list their chats.
5. If it works → record as connected.

### Service: WhatsApp (if user uses it)

```
Let's try connecting WhatsApp.
```

1. Search for WhatsApp MCP availability: web search for `"whatsapp MCP server"`.
2. If available → guide through setup.
3. If not available → tell user:
   ```
   WhatsApp doesn't have a reliable MCP connection yet.
   Workaround: You can forward important WhatsApp messages to Telegram,
   or screenshot them and drop into INBOX/ for me to process.
   ```

### Service: Signal (if user uses it)

Same approach as WhatsApp — search for MCP, try to connect, offer workarounds if not available.

### Service: Gmail

```
Let's connect your Gmail so I can search your emails and help you draft replies.
```

**Option A: IMAP MCP**
1. Tell the user:
   ```
   To connect Gmail, you'll need to create an "App Password" in your Google account.
   This is a special password just for this connection.

   1. Go to https://myaccount.google.com/apppasswords
   2. You may need to enable 2-Factor Authentication first
      (at https://myaccount.google.com/signinoptions/two-step-verification)
   3. Click "Create app password"
   4. Name it something like "Second Brain"
   5. Google will show you a 16-character password — copy it and paste it here
   ```
2. Configure IMAP:
   - Server: `imap.gmail.com`, port: `993`, SSL: true
   - SMTP: `smtp.gmail.com`, port: `587`, TLS: true
3. Test: `imap_get_latest_emails` with limit 3.

**Option B: Claude AI built-in Gmail connector**
→ Check via `ToolSearch` if built-in Google/Gmail tools exist.

### Service: Google Calendar

```
Let's connect your Google Calendar so I know about your meetings.
```

**Option A: CalDAV MCP**
1. Uses the same App Password from Gmail setup.
2. CalDAV URL: `https://apidata.googleusercontent.com/caldav/v2/`
3. Test: `get_calendar_events_from_icloud` for today.

**Option B: Dedicated Google Calendar MCP**
→ Search for one if CalDAV doesn't work.

### Service: Fireflies.ai (if user records meetings)

```
You mentioned you record meetings. Let's connect that so I can
automatically process your meeting transcripts.
```

**Setup for Fireflies:**
1. Get API key: Go to https://app.fireflies.ai/integrations → API Key
2. Create `.env.local` file with:
   ```
   FIREFLIES_API_KEY=your-key-here
   ```
3. Check for Fireflies MCP: `ToolSearch` for "fireflies".
4. Test: `fireflies_get_transcripts` with limit 1.

**Setup for Otter.ai, Grain, tl;dv, Fathom:**
- Search for MCP availability for each
- If no MCP: "You can export transcripts as text and drop them in INBOX/"

**Setup for manual recording (phone/Zoom recording):**
```
If you record calls on your phone or via Zoom, you can:
1. Get them transcribed (Fireflies, Otter, or even Mac's built-in Dictation)
2. Drop the transcript text file into INBOX/
3. I'll process it — extract action items, people, decisions, everything.
```

### Service: Google Drive / Notion / Other Docs

```
Let's try connecting your document storage.
```

- Search for appropriate MCP
- If available → connect and test
- If not → "You can share specific documents by dropping them in INBOX/"

### Service: Other (any additional service the user mentioned)

For each remaining service:
1. Check MCP availability (web search or npm search)
2. If available → attempt connection
3. If not → offer INBOX/ workaround
4. Don't spend more than 5 minutes per service — move on and note for later

---

## Phase 4: Configure Permissions (5 min)

Create `.claude/settings.local.json` with appropriate permissions based on what was connected.

Start with base permissions:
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
- Todoist → add `"mcp__todoist__*"` to allow
- Telegram → add read tools to allow; `tg_send` requires approval
- IMAP → add search/read tools to allow; send/delete requires approval
- CalDAV → add `"mcp__icloud-calendar__*"` to allow
- Fireflies → add `"mcp__fireflies__*"` to allow
- Any other connected service → add read tools to allow; write/send tools require approval

**SAFETY RULE:** Message-sending and deletion tools should ALWAYS require user approval. Never auto-allow outbound actions.

---

## Phase 5: Adapt Commands for User's Setup (5 min)

Based on which services were connected, update the command files.

### For each command in `.claude/commands/`:
1. Read the command file
2. If a service referenced in the command is NOT connected → add a note that the step should be skipped
3. Update the preflight check to only list connected servers

### Update `connected_services` in `.sync-state/sessions.json`:
```json
{
  "connected_services": ["todoist", "telegram", "gmail", ...]
}
```

### Update Todoist Rule
If the user has Todoist with existing projects, update the Todoist Rule in each command:
- Replace any example project names with the user's actual project names.

---

## Phase 6: Test Everything (5 min)

```
Great! Let's test that everything works.
I'm going to do a quick check of all connected services.
```

### Run a mini start-day:
1. Load HOT tier (read all `hot/` files) → verify they have content
2. For each connected service, run a lightweight test
3. Report results in a clear table:

```
## Setup Test Results

| Service | Status | Notes |
|---------|--------|-------|
| Todoist | [status] | [details] |
| Telegram | [status] | [details] |
| Gmail | [status] | [details] |
| Calendar | [status] | [details] |
| [etc.] | [status] | [details] |

[Summary of what's working and what's pending]
```

---

## Phase 7: First Commit & Wrap Up (2 min)

```
Everything is set up! Let me save all of this and make your first commit.
```

1. Delete this `ONBOARD.md` file (it's no longer needed)
2. Update `README-FOR-CLAUDE.md` to reflect the user's actual connected services
3. Initialize `.sync-state/sessions.json` with the first session data and connected services list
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
- Your identity, goals, key people, and priorities are loaded
- [X] services connected: [list them]
- [Y] services to add later: [list them]
- 9 commands available

### Daily Workflow
- Morning: Say "good morning" or type /start-day
- During the day: Ask me anything, drop files in INBOX/
- Evening: Type /end-day to close out
- End of any session: Type /finish-session to save what we discussed

### Key Commands
| Command | What It Does |
|---------|-------------|
| /start-day | Morning briefing — what happened, what's next |
| /end-day | Close out the day, prep for tomorrow |
| /finish-session | Save everything from this conversation |
| /prep-meeting [name] | Get ready for a meeting |
| /follow-up [person] | Check on someone + draft a message |
| /draft-reply | Help you reply to a message or email |
| /plan-week | Sunday/Monday weekly planning ritual |
| /organize-brain | Clean up and organize your knowledge |
| /process-inbox | Process files you dropped in INBOX/ |

### Tips
- Just talk to me naturally — I'll figure out what to do
- Drop any file into the INBOX/ folder and I'll process it
- I'll always show you draft messages before sending anything
- Run /organize-brain once a week to keep things clean
- Everything is saved in Git — you can access from any device by cloning this repo

### What's Next?
- Tomorrow morning, say "good morning" and I'll give you a full briefing
- If you want to add more services later, just ask me — I can guide you through it
- If something doesn't work, just tell me and we'll fix it together

Enjoy your Second Brain!
```
