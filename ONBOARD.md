# Second Brain - Interactive Onboarding

**Welcome!** This file guides Claude Code through setting up your personal Second Brain.

> **How to use:** Open Claude Code in this directory and say: *"Run the onboarding from ONBOARD.md"*
> Claude will ask you questions interactively and set everything up.

---

## Onboarding Instructions for Claude

You are setting up a new Second Brain for a new user. This is their first time using Claude Code and possibly their first time using a terminal. Be friendly, patient, and explain what you're doing at each step in plain language. Avoid jargon.

**IMPORTANT:** After completing ALL phases, DELETE this ONBOARD.md file and commit. It's a one-time setup guide.

### Global vs Project-Level Config

- **Built-in Claude AI connectors** (Todoist, Telegram, Slack, MS365, etc. enabled at claude.ai/settings/connectors) are automatically global, tied to the user's account. Available everywhere.
- **Custom MCP servers** (like IMAP for Gmail, Atlassian for Jira/Confluence) are configured in this project's `.mcp.json`. They only work inside the second-brain folder, which is fine - these integrations are a Second Brain feature, not needed in other projects.
- **Claude Code CLI** itself is installed globally and works in any folder for coding, writing, research, etc.

---

## Phase 0: Prerequisites Check (2 min)

The user should have already completed the steps in SETUP-FOR-FRIEND.md. Quickly verify:

```bash
brew --version      # Should show Homebrew version
node --version      # Should show Node version
python3 --version   # Should show Python 3.10 or higher
uv --version        # Should show uv version (Python package manager)
gh auth status      # Should show "Logged in to github.com"
git remote -v       # Should show their second-brain repo
claude --version    # Should show Claude Code version
```

**If `uv` is missing**, install it:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**If `python3` is missing or below 3.10**, install it:
```bash
brew install python@3.12
```

If anything else is missing, the detailed installation steps are in SETUP-FOR-FRIEND.md - walk the user through the relevant step. Otherwise, move on to Phase 1.

---

## Phase 1: Meet the User (5-10 min)

Now we're inside Claude Code in the second-brain directory. Ask these questions one at a time. Wait for each answer before moving on. Be warm and conversational.

### 1.1: Basic Identity
```
Welcome to your Second Brain! I'm going to be your AI assistant - I'll remember
everything, track your tasks, prep you for meetings, and help you stay on top of things.

Let's start with the basics so I know who I'm working with.

1. What's your full name?
2. What do you do for work? (Job title, company, or "independent/freelance")
3. Give me a 2-3 sentence description of yourself - what would you want me to always know about you?
```

> Write answers to `hot/IDENTITY.md` using the template structure already there.

### 1.2: Goals & Direction
```
What are your main goals or priorities right now?
These can be work goals, personal goals, or both.
Just list 3-5 things you're focused on.
```

> Write answers to `hot/GOALS.md`.

### 1.3: Key People
```
Who are the most important people in your life that I should know about?
Think: family, close friends, business partners, boss, key colleagues.
For each person, tell me:
- Their name
- Who they are to you (wife, brother, boss, business partner, etc.)
- Anything important I should know about them
```

> Write answers to `hot/KEY-PEOPLE.md`.
> For each person, also create a person file in `warm/people/[firstname-lastname].md` using `.templates/person-file-template.md`.
> Add each person to `.sync-state/person-tracking.json`.

### 1.4: Current Projects
```
What are you currently working on? List your active projects or areas of focus.
For each one, give me a quick status (just started, in progress, almost done, etc.)
```

> Write answers to `hot/ACTIVE-PROJECTS.md`.

### 1.5: Reference Info (Optional)
```
Any important reference info you want me to always have on hand?
Things like: phone numbers, addresses, important account IDs, etc.
(You can skip this and add later - just say "skip")
```

> Write answers to `hot/REFERENCE.md` (or leave the placeholder if skipped).

### 1.6: This Week
```
What's on your plate this week? What are the most urgent things?
```

> Write answers to `hot/URGENT.md`.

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

WORK COLLABORATION:
- Microsoft Teams?
- Slack? (If yes: what workspace?)
- Office 365 / Outlook for work?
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
- SharePoint / OneDrive?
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
- Confluence?
- Linear?
- GitHub Issues?
- Notion?
- Monday.com?
- ClickUp?
- Basecamp?
- Other?

SOCIAL & OTHER:
- LinkedIn (do you use it actively)?
- Twitter/X?
- Reddit?
- Any other tools you use daily?
```

> Record ALL answers in a temporary note (don't commit yet).
> Categorize each tool as: **can connect now** / **can connect later** / **no MCP available**.

### How to Determine Connectability

**Likely connectable now (built-in Claude AI MCP connectors):**
- Todoist, Telegram, Slack, MS365 (Outlook, Teams, SharePoint, OneDrive), Figma, Google services (via IMAP/CalDAV), Brave Search, Chrome DevTools

**Connectable with setup (community/third-party MCP servers):**
- Jira / Confluence via `sooperset/mcp-atlassian` (needs Atlassian API token)
- Fireflies.ai via built-in `fireflies` MCP (needs API key from https://app.fireflies.ai/integrations)
- WhatsApp via `lharries/whatsapp-mcp` (advanced setup - Go bridge + Python MCP server)
- iCloud Calendar via built-in connector or `icloud-calendar` MCP
- Search npm/GitHub for `[service-name]-mcp` or `mcp-[service-name]` for others
- Notion, Linear, Signal - check for MCP availability
- Others - do a quick web search: `"[service] MCP server claude"` to check availability

**Not connectable / manual only:**
- Some services have no MCP integration yet
- For these, tell the user: "I can't connect to [X] directly, but you can always drop files or screenshots into INBOX/ and I'll process them."

### Present the Integration Plan

After gathering all answers, present:
```
Here's what I can set up for you:

CONNECTING NOW:
- [Service 1] - [why it's useful]
- [Service 2] - [why it's useful]

CAN ADD LATER:
- [Service 3] - [brief note on what's needed]

NOT AVAILABLE YET:
- [Service 4] - you can use INBOX/ to share info from this manually

Let's start connecting the ones we can do now.
```

---

## Phase 3: Connect Services (20-30 min)

Work through each connectable service in priority order. For each service:
1. Explain what it does ("This lets me read your emails and help you draft replies")
2. Walk through setup step by step
3. Test the connection
4. Record result

### Important: Built-in vs Custom MCP

**First, check what's already available.** The user may have enabled connectors at claude.ai/settings/connectors before starting. Run `ToolSearch` for each service to see what's already loaded. Built-in Claude AI connectors (prefixed with `mcp__claude_ai_*`) are automatically global.

**For any custom MCP server** you need to install (like IMAP for Gmail), add it to the project:
```bash
claude mcp add server-name --scope project --transport stdio npx -y package-name
```
Custom servers are kept in `.mcp.json` inside the second-brain folder - they're specific to this project.

### Priority Order
1. **Task Manager** (Todoist recommended - or whatever they use)
2. **Primary Messaging** (Telegram, WhatsApp, Signal - whatever they use most)
3. **Email** (Gmail, Outlook, etc.)
4. **Calendar** (Google, Apple, iCloud, etc.)
5. **Work Collaboration** (Slack, MS365/Teams - if they use them)
6. **Project Management** (Jira/Confluence - if they use them)
7. **Brave Search** (web search - useful for everyone)
8. **Chrome DevTools** (browser automation - useful for everyone)
9. **Meeting Recording** (Fireflies, Otter, etc. - if they use one)
10. **Documents** (Google Drive, Notion, SharePoint, etc.)
11. **Everything else**

### Service: Todoist

**Priority: HIGH** - This is the source of truth for all action items.

```
Do you use Todoist for task management?
- If yes: Great, we'll connect it.
- If no: I recommend it - it's free and works great with this system.
  Want to set it up now? (It takes 2 minutes at todoist.com)
  If you prefer [their tool], we can try connecting that instead.
```

**Setup steps:**
1. Todoist connects via Claude Code's built-in MCP connector.
2. Check if already available: `ToolSearch` for "todoist".
3. If not available, guide the user to enable it in Claude Code settings.
4. Test: `todoist_task_get` with filter `today`.
5. If it works, record as connected in `.sync-state/sessions.json` under `connected_services`.
6. Ask: "Do you have any existing projects in Todoist? What are they called?"
   Note these for the Todoist Rule in commands.

**If they use a different task manager:**
- Apple Reminders, Google Tasks, Notion, TickTick - check for MCP availability
- If no MCP exists, recommend Todoist as a companion tool: "You can keep using [X] for daily tasks, and we'll use Todoist specifically for tracking action items from your Second Brain."

### Service: Telegram

```
Let's connect Telegram so I can read your messages and help you draft replies.
```

**Setup steps:**
1. Check if Telegram MCP is available: `ToolSearch` for "telegram".
2. If available as built-in Claude AI connector, test with `tg_me`.
3. If needs manual setup:
   - Search for the best available Telegram MCP server
   - Guide the user through installation and authentication
4. Test: `tg_dialogs` should list their chats.
5. If it works, record as connected.

### Service: WhatsApp (if user uses it)

```
Let's try connecting WhatsApp. Fair warning - this one is more complex than
others. It requires a Go bridge program and a Python MCP server. We can skip
it for now and add it later if you prefer.
```

**Setup (advanced - offer to defer):**
1. Requires the `lharries/whatsapp-mcp` project
2. Two components: a Go bridge (connects to WhatsApp Web) and a Python MCP server
3. The bridge needs to be compiled and run, then paired via QR code
4. If the user wants to proceed, guide through the GitHub README
5. If not, tell the user:
   ```
   No problem. You can forward important WhatsApp messages to Telegram,
   or screenshot them and drop into INBOX/ for me to process.
   We can always set this up later.
   ```

### Service: Signal (if user uses it)

Same approach as WhatsApp - search for MCP, try to connect, offer workarounds if not available.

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
   5. Google will show you a 16-character password - copy it and paste it here
   ```
2. Configure IMAP:
   - Server: `imap.gmail.com`, port: `993`, SSL: true
   - SMTP: `smtp.gmail.com`, port: `587`, TLS: true
3. Test: `imap_get_latest_emails` with limit 3.

**Option B: Claude AI built-in Gmail connector**
Check via `ToolSearch` if built-in Google/Gmail tools exist.

**Email Attachments (automatic):**
Once Gmail is connected via IMAP, the attachment download script (`scripts/fetch-attachment.py`) will work automatically. It reads credentials from the same IMAP MCP config. No extra setup needed - the commands already know how to use it when they encounter emails with attachments.

### Service: MS365 / Office 365 (if user uses it for work)

```
Let's connect your Office 365 account. This gives me access to your Outlook
email, calendar, Teams messages, SharePoint, and OneDrive - all through one
connection.
```

**Setup steps:**
1. MS365 connects via Claude's built-in MCP connector.
2. Go to claude.ai/settings/connectors and enable the Microsoft 365 connector.
3. Sign in with your work Microsoft account when prompted.
4. This provides access to: Outlook email, Outlook calendar, Teams messages, SharePoint, OneDrive.
5. Check if available: `ToolSearch` for "ms365".
6. Test: `mcp__ms365__outlook_email_search` with a simple query.
7. If it works, record as connected.

**Note:** Some organizations may restrict third-party app access. If the sign-in fails with a permissions error, the user may need to ask their IT admin to approve the connection.

### Service: Slack (if user uses it)

```
Let's connect your Slack workspace so I can read channels, search messages,
and help you draft replies.
```

**Option A: Built-in Claude AI Slack connector (recommended)**
1. Go to claude.ai/settings/connectors and enable the Slack connector.
2. Authorize access to your Slack workspace when prompted.
3. This provides: channel reading, message searching, sending messages.
4. Check if available: `ToolSearch` for "slack".
5. Test: `mcp__claude_ai_Slack__slack_search_channels` with a simple query.

**Option B: Custom Slack MCP server**
- For advanced use cases or if the built-in connector doesn't cover what's needed
- Search for community Slack MCP servers

### Service: Jira / Confluence (if user uses them)

```
Let's connect Jira and Confluence so I can track your tickets, search
documentation, and help with project management.
```

**Setup steps:**
1. The user needs an Atlassian API token:
   ```
   1. Go to https://id.atlassian.com/manage-profile/security/api-tokens
   2. Click "Create API token"
   3. Name it "Second Brain"
   4. Copy the token - you'll need it in a moment
   ```
2. Add as project MCP server:
   ```bash
   claude mcp add atlassian --scope project --transport stdio -- uvx mcp-atlassian
   ```
3. Then edit `.mcp.json` to add the environment variables:
   ```json
   {
     "mcpServers": {
       "atlassian": {
         "command": "uvx",
         "args": ["mcp-atlassian"],
         "env": {
           "JIRA_URL": "https://your-domain.atlassian.net",
           "JIRA_USERNAME": "your-email@example.com",
           "JIRA_API_TOKEN": "your-api-token",
           "CONFLUENCE_URL": "https://your-domain.atlassian.net/wiki",
           "CONFLUENCE_USERNAME": "your-email@example.com",
           "CONFLUENCE_API_TOKEN": "your-api-token"
         }
       }
     }
   }
   ```
   (The Jira and Confluence tokens are the same - it's one Atlassian API token.)
4. Test: `ToolSearch` for "jira" then try `mcp__atlassian__jira_get_all_projects`.
5. If it works, record as connected.
6. Ask: "What's your main Jira project key?" (e.g., "PROJ", "ENG") - note this for commands.

### Service: Google Calendar

```
Let's connect your Google Calendar so I know about your meetings.
```

**Option A: CalDAV MCP**
1. Uses the same App Password from Gmail setup.
2. CalDAV URL: `https://apidata.googleusercontent.com/caldav/v2/`
3. Test: `get_calendar_events_from_icloud` for today.

**Option B: Dedicated Google Calendar MCP**
Search for one if CalDAV doesn't work.

### Service: iCloud Calendar

```
Let's connect your Apple Calendar so I can see your schedule.
```

1. Check if available via built-in connector: `ToolSearch` for "icloud calendar".
2. If available, test: `mcp__icloud-calendar__get_my_icloud_calendars`.
3. If it works, record as connected.

### Service: Fireflies.ai (if user records meetings)

```
You mentioned you record meetings. Let's connect that so I can
automatically process your meeting transcripts.
```

**Setup for Fireflies:**
1. Get API key: Go to https://app.fireflies.ai/integrations and find the API Key section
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
3. I'll process it - extract action items, people, decisions, everything.
```

### Service: Google Drive / Notion / Other Docs

```
Let's try connecting your document storage.
```

- Search for appropriate MCP
- If available, connect and test
- If not: "You can share specific documents by dropping them in INBOX/"

### Service: Brave Search (recommended for everyone)

```
I'm going to set up Brave Search - this gives me the ability to search the web
for you. Useful for research, fact-checking, finding contact info, and staying
up to date on things.
```

**Setup steps:**
1. The user needs a free Brave Search API key:
   - Go to https://brave.com/search/api/
   - Sign up for a free account (2,000 queries/month free)
   - Copy the API key
2. Add as project MCP server:
   ```bash
   claude mcp add brave-search --scope project --transport stdio -- npx -y @modelcontextprotocol/server-brave-search
   ```
3. Set the API key as environment variable in `.mcp.json` - edit the file to add:
   ```json
   "env": { "BRAVE_API_KEY": "their-key-here" }
   ```
4. Test: `ToolSearch` for "brave search" then `brave_web_search` with query "test", count 1.
5. If it works, record as connected.

### Service: Chrome DevTools (recommended for everyone)

```
I'm going to set up Chrome DevTools integration. This lets me see and interact
with web pages open in your Chrome browser. Useful for reading articles,
filling forms, and general web automation.

For this to work, Chrome needs to be running with remote debugging enabled.
```

**Setup steps:**
1. Add as project MCP server:
   ```bash
   claude mcp add chrome-devtools --scope project --transport stdio -- npx chrome-devtools-mcp@latest
   ```
2. Chrome needs to be launched with remote debugging. Create a shortcut or alias:
   ```bash
   # On Mac, you can create an alias in your shell profile:
   alias chrome-debug='/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --remote-debugging-port=9222'
   ```
   Or tell the user: "Whenever you want me to interact with your browser, quit Chrome and relaunch it from Terminal with:
   ```
   /Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --remote-debugging-port=9222
   ```
3. Test: `ToolSearch` for "chrome devtools" then `mcp__chrome-devtools__list_pages` should return a list of open tabs.
4. If it works, record as connected.
5. Note: this service only works when Chrome is open with debug mode. It's optional - everything else works without it.

### Service: Claude Chrome Extension (install for convenience)

```
There's also a Claude Chrome Extension - it lets you use Claude directly
in your browser. You can highlight text on any page and ask Claude about it,
or use Claude to help navigate and fill forms in your browser.

It's separate from Second Brain but very useful as a companion tool.
```

**Setup steps:**
1. Go to https://chromewebstore.google.com/detail/claude/fcoeoabgfenejglbffodgkkbkcdhcgfn
2. Click "Add to Chrome"
3. Pin the extension: click the puzzle piece icon in Chrome and click the pin next to "Claude"
4. Sign in with the same Anthropic account used for Claude Code
5. That's it - the extension works independently, no MCP setup needed

**Note:** The Chrome extension is NOT recorded in `connected_services` - it's a standalone browser tool, not an MCP integration.

### Service: Other (any additional service the user mentioned)

For each remaining service:
1. Check MCP availability (web search or npm search)
2. If available, attempt connection
3. If not, offer INBOX/ workaround
4. Don't spend more than 5 minutes per service - move on and note for later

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
      "Bash(mkdir *)",
      "Bash(python3 scripts/*)"
    ],
    "deny": []
  }
}
```

Add MCP tool permissions based on what was connected:
- Todoist: add `"mcp__todoist__*"` to allow
- Telegram: add read tools to allow; `tg_send` requires approval
- IMAP: add search/read tools to allow; send/delete requires approval
- CalDAV / iCloud Calendar: add `"mcp__icloud-calendar__*"` to allow
- MS365: add read/search tools to allow; send tools require approval
- Slack: add read/search tools to allow; `slack_send_message` requires approval
- Atlassian (Jira/Confluence): add read/search tools to allow; create/update/delete require approval
- Fireflies: add `"mcp__fireflies__*"` to allow
- Brave Search: add `"mcp__brave-search__brave_web_search"` to allow
- Chrome DevTools: add `"mcp__chrome-devtools__*"` to allow (read-only browser interaction is safe)
- Memory server: add `"mcp__memory__*"` to allow
- Any other connected service: add read tools to allow; write/send tools require approval

**SAFETY RULE:** Message-sending and deletion tools should ALWAYS require user approval. Never auto-allow outbound actions.

---

## Phase 5: Adapt Commands for User's Setup (5 min)

Based on which services were connected, update the command files.

The system has 15 skills organized in three groups:

**Daily Ops:** `/start-day`, `/end-day`, `/finish-session`, `/process-inbox`, `/review-actions`
**Execution & Automation:** `/prep-meeting`, `/follow-up`, `/draft-reply`, `/send-update`, `/check-in`, `/find-time`, `/daily-post`
**Maintenance:** `/plan-week`, `/organize-brain`, `/weekly-report`

### For each command in `.claude/commands/`:
1. Read the command file
2. If a service referenced in the command is NOT connected, add a note that the step should be skipped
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
1. Load HOT tier (read all `hot/` files) - verify they have content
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
| MS365 | [status] | [details] |
| Slack | [status] | [details] |
| Jira | [status] | [details] |
| [etc.] | [status] | [details] |

[Summary of what's working and what's pending]
```

---

## Phase 7: Set Up Telegram Bot - Mobile Access (10-15 min, optional)

```
One last cool thing - we can set up a Telegram bot that lets you use your
Second Brain from your phone. You'll be able to:
- Send text messages and get answers
- Send voice messages and get voice replies
- Run any skill (/startday, /endday, etc.) from Telegram
- Send photos and documents - they go straight into INBOX/

This means your Mac runs the brain 24/7, and you can access it from anywhere.

Want to set this up? (It's optional - you can always add it later.)
```

**If yes, proceed. If no, skip to Phase 7.5.**

### 7.1: Create a Telegram Bot

Walk the user through:
1. Open Telegram and search for **@BotFather**
2. Send `/newbot`
3. Choose a name (e.g. "My Second Brain")
4. Choose a username (e.g. `mysecondbrainbot` - must end in `bot`)
5. BotFather will give you a **token** - copy it

### 7.2: Get API Keys (Optional - for Voice)

```
The bot works with text out of the box. But if you want voice messages
(you speak, it speaks back), we need two extra API keys.
This is optional - text works fine without them.
```

**For voice (optional):**
1. **OpenAI API key** (for Whisper speech-to-text):
   - Go to https://platform.openai.com/api-keys
   - Create a key
2. **ElevenLabs API key** (for text-to-speech):
   - Go to https://elevenlabs.io - sign up, then find your API key
   - Free tier gives you enough for personal use

### 7.3: Configure the Bot

Create the `.env` file:
```bash
cat > tools/telegram-bot/.env << 'EOF'
TELEGRAM_BOT_TOKEN=<their-bot-token>
ALLOWED_USER_IDS=
OPENAI_API_KEY=<optional-for-voice>
ELEVENLABS_API_KEY=<optional-for-voice>
EOF
```

### 7.4: Run Setup

```bash
chmod +x tools/telegram-bot/setup.sh
bash tools/telegram-bot/setup.sh
```

This will:
- Create a Python virtual environment
- Install dependencies
- Set up a LaunchAgent so the bot starts automatically on login
- Start the bot via `caffeinate` to prevent your Mac from sleeping during operation

**Technical note:** The bot uses a 10MB readline buffer (`limit=10*1024*1024`) in its asyncio subprocess handling to accommodate Claude's large JSON streaming events. This is already configured in the bot code - no action needed.

### 7.5: Get User ID and Lock Down

1. Open Telegram and send `/start` to the bot
2. The bot will reply with your **Telegram user ID** (a number)
3. Add it to the `.env` file:
   ```
   ALLOWED_USER_IDS=<their-user-id>
   ```
4. Restart the bot:
   ```bash
   launchctl unload ~/Library/LaunchAgents/com.secondbrain.telegram-bot.plist
   launchctl load ~/Library/LaunchAgents/com.secondbrain.telegram-bot.plist
   ```

### 7.6: Test

- Send a text message - should get a response
- Send `/startday` - should run the morning briefing
- Send a photo - should say "Saved to INBOX/"
- If voice configured: send a voice message - should get voice reply

**Record as connected in session state if working.**

---

## Phase 7.5: Optional - Fragment Memory Server (5 min)

```
Want even smarter assistance? The Fragment Memory server gives me persistent
memory across sessions - I'll remember your preferences, past decisions,
and learn from mistakes. Without it I start fresh each conversation.
With it, I get better over time.

Want to set this up? (It's optional - you can always add it later.)
```

**If yes, proceed. If no, skip to Phase 7.7.**

### Setup steps:

1. The memory server code is already included in `tools/memory-server/`.

2. Install dependencies:
   ```bash
   cd tools/memory-server && uv pip install mcp
   ```

3. Add the MCP server config. Edit `~/.claude.json` and add this to the `mcpServers` section:
   ```json
   {
     "mcpServers": {
       "memory": {
         "command": "python3",
         "args": ["tools/memory-server/server.py"],
         "cwd": "<full-path-to-second-brain-directory>"
       }
     }
   }
   ```
   Replace `<full-path-to-second-brain-directory>` with the actual absolute path (e.g. `/Users/username/Code/second-brain`).

4. Test: Ask Claude to run `memory_stats` - it should return an empty stats response (no memories stored yet).

5. If it works, the memory will start accumulating naturally as you use the system. Claude will remember things like:
   - Your preferences and communication style
   - Decisions you've made and why
   - Patterns in your workflow
   - Mistakes to avoid repeating

---

## Phase 7.7: Optional - Proactive Action Engine (10 min)

```
The Proactive Layer monitors your channels (email, Slack, calendar, etc.)
every 5 minutes and alerts you via Telegram when something important happens.
For example: upcoming meetings, emails that need urgent replies, or tasks
that are overdue.

This requires the Telegram Bot to be set up first (Phase 7).

Want to set this up? (It's optional - you can always add it later.)
```

**If yes, proceed. If no, skip to Phase 8.**
**If Telegram Bot was not set up, skip this phase** - the proactive engine needs Telegram to send alerts.

### Setup steps:

1. The proactive engine code is in `tools/proactive/`.

2. Install dependencies:
   ```bash
   cd tools/proactive && uv pip install -r requirements.txt
   ```

3. Create the `PROACTIVE.md` config file in the project root. This tells the engine what to monitor and how aggressively to alert. Use this template:
   ```markdown
   # Proactive Monitoring Config

   ## Alert Channels
   - Primary: Telegram Bot

   ## Monitoring Rules
   - Calendar: Alert 15 min before meetings
   - Email: Flag urgent/time-sensitive emails
   - Tasks: Alert on overdue Todoist tasks
   - Slack: Monitor for direct mentions and DMs

   ## Quiet Hours
   - No alerts between 22:00 and 08:00
   - Weekends: reduced monitoring (urgent only)

   ## Escalation
   - If no response to alert within 30 min, re-alert once
   - Maximum 2 alerts per event
   ```
   Adjust the rules based on the user's preferences.

4. Create a LaunchAgent for the heartbeat process:
   ```bash
   cat > ~/Library/LaunchAgents/com.secondbrain.proactive.plist << 'EOF'
   <?xml version="1.0" encoding="UTF-8"?>
   <!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
   <plist version="1.0">
   <dict>
     <key>Label</key>
     <string>com.secondbrain.proactive</string>
     <key>ProgramArguments</key>
     <array>
       <string>python3</string>
       <string>tools/proactive/heartbeat.py</string>
     </array>
     <key>WorkingDirectory</key>
     <string>SECOND_BRAIN_PATH</string>
     <key>StartInterval</key>
     <integer>300</integer>
     <key>RunAtLoad</key>
     <true/>
     <key>StandardOutPath</key>
     <string>tools/proactive/heartbeat.log</string>
     <key>StandardErrorPath</key>
     <string>tools/proactive/heartbeat.log</string>
   </dict>
   </plist>
   EOF
   ```
   Replace `SECOND_BRAIN_PATH` with the actual absolute path to the second-brain directory.

5. Load the agent:
   ```bash
   launchctl load ~/Library/LaunchAgents/com.secondbrain.proactive.plist
   ```

6. Test with a dry run:
   ```bash
   python3 tools/proactive/heartbeat.py --dry-run
   ```
   This should show what the engine would check and alert on, without actually sending any messages.

7. If it works, record as connected.

---

## Phase 8: First Commit & Wrap Up (2 min)

```
Everything is set up! Let me save all of this and make your first commit.
```

1. Delete this `ONBOARD.md` file (it's no longer needed)
2. Update `README-FOR-CLAUDE.md` to reflect the user's actual connected services
3. Initialize `.sync-state/sessions.json` with the first session data and connected services list
4. Stage and commit:

```bash
git add -A
git commit -m "Initial Second Brain setup - onboarding complete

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
- 15 commands available

### Daily Workflow
- Morning: Say "good morning" or type /start-day
- During the day: Ask me anything, drop files in INBOX/
- Evening: Type /end-day to close out
- End of any session: Type /finish-session to save what we discussed

### All Commands

**Daily Ops**
| Command | What It Does |
|---------|-------------|
| /start-day | Morning briefing - what happened overnight, what's ahead |
| /end-day | Close out the day, prep for tomorrow |
| /finish-session | Save everything from this conversation |
| /process-inbox | Process files you dropped in INBOX/ |
| /review-actions | Check all pending action items and follow-ups |

**Execution & Automation**
| Command | What It Does |
|---------|-------------|
| /prep-meeting [name] | Get ready for a meeting - context, agenda, talking points |
| /follow-up [person] | Check on someone and draft a message |
| /draft-reply | Help you reply to a message or email |
| /send-update | Draft and send a status update |
| /check-in [person] | Quick check-in with someone - lighter than follow-up |
| /find-time | Find available time slots in your calendar |
| /daily-post | Draft a daily social/team post |

**Maintenance**
| Command | What It Does |
|---------|-------------|
| /plan-week | Sunday/Monday weekly planning ritual |
| /organize-brain | Clean up and organize your knowledge |
| /weekly-report | Generate a weekly summary report |

### Tips
- Just talk to me naturally - I'll figure out what to do
- Drop any file into the INBOX/ folder and I'll process it
- I'll always show you draft messages before sending anything
- Run /organize-brain once a week to keep things clean
- Everything is saved in Git - you can access from any device by cloning this repo
- If Telegram Bot is set up: message the bot from your phone to use Second Brain on the go
- If Memory Server is set up: I'll get smarter over time as I learn your preferences

### What's Next?
- Tomorrow morning, say "good morning" and I'll give you a full briefing
- If you want to add more services later, just ask me - I can guide you through it
- If something doesn't work, just tell me and we'll fix it together

Enjoy your Second Brain!
```
