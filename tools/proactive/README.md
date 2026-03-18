# Proactive Layer

The proactive layer is a background daemon that monitors all your communication channels (Slack, Jira, Email, WhatsApp, Todoist, Calendar) and sends you Telegram notifications when something important happens. It runs every 5 minutes via a macOS LaunchAgent.

## Architecture

### v3 - FOCUS.json Scoring (Zero-cost per cycle)

The heartbeat runs a deterministic scoring loop with zero LLM calls per cycle:

```
checkers -> events -> score against FOCUS.json -> route by score
```

1. **Checkers** poll each channel for new events (Slack DMs, Jira comments, emails, etc.)
2. **Scoring engine** scores each event (0-100) against `FOCUS.json` - a live priority file written by your skills during `/start-day`, `/end-day`, etc.
3. **Router** decides what to do based on score:
   - **NOTIFY** (score >= 60): Send Telegram notification immediately
   - **BATCH** (score >= 40): Send as part of a batch summary
   - **LOG** (score >= 20): Silently log for context
   - **SKIP** (score < 20): Discard

### FOCUS.json

The scoring engine reads `.sync-state/FOCUS.json` which contains:
- `focus_items`: Current priorities with keywords and importance
- `hot_people`: People you are actively working with
- `waiting_on`: People you are waiting for a response from
- `suppress`: Patterns to suppress (temporary mutes)
- `expires_at`: When the focus data becomes stale

When FOCUS.json is stale or missing, the system enters **fallback mode** - only calendar events, overdue Todoist tasks, and CRITICAL contacts get through.

### Scoring breakdown (0-100 points)

| Component | Points | Description |
|-----------|--------|-------------|
| Person match (waiting_on + topic) | 40 | They replied to something you need |
| Person match (hot_people) | 35 | Someone you are actively working with |
| Person match (CRITICAL contact) | 35 | From PROACTIVE.md static tiers |
| Topic match (critical focus item) | 20 | Keywords match a critical priority |
| Source urgency (calendar) | 15 | Meeting starting soon |
| Source urgency (todoist overdue) | 10 | Overdue task |
| DM / mention bonus | 5 | Direct message or @mention |

### Proactive Triggers

In addition to channel polling, the system generates internal triggers:
- **Deadline reminders**: From person-tracking.json deadlines
- **Silence alerts**: Expected interactions that are overdue
- **Commitment reminders**: Items from URGENT.md due today
- **Follow-up reminders**: Unanswered approval requests

## File Structure

```
tools/proactive/
  heartbeat.py          # Main daemon entry point
  scoring.py            # FOCUS.json scoring engine
  config.py             # PROACTIVE.md parser + secret loader
  state.py              # State management (state.json)
  event.py              # Event dataclass and enums
  notify.py             # Telegram notification sender
  context.py            # Context bundle builder for Claude analysis
  triggers.py           # Proactive trigger generator
  actions.py            # Action executors (send approved replies)
  escalate.py           # Claude escalation (draft responses)
  checkers/
    __init__.py          # BaseChecker + registry
    todoist_checker.py   # Todoist overdue/due-soon
    calendar_checker.py  # MS365 calendar (upcoming meetings)
    slack_checker.py     # Slack DMs + @mentions
    jira_checker.py      # Jira comments on assigned/watched tickets
    email_checker.py     # MS365 unread emails
    whatsapp_checker.py  # WhatsApp messages (local SQLite)
```

## Setup

### 1. Install dependencies

```bash
cd tools/proactive
python3 -m venv venv
source venv/bin/activate
pip install httpx
```

### 2. Configure PROACTIVE.md

Edit `PROACTIVE.md` in the repo root to set:
- Active hours and timezone
- Channel monitoring rules
- Contact priority levels (CRITICAL, HIGH, MEDIUM, LOW)

### 3. Configure secrets

The proactive layer loads secrets from existing locations:

| Secret | Location | Purpose |
|--------|----------|---------|
| Telegram bot token | `tools/telegram-bot/.env` | Send notifications |
| Telegram chat ID | `tools/telegram-bot/.env` (ALLOWED_USER_IDS) | Your DM chat |
| Slack bot token | `secrets/slack.env` | Send Slack messages |
| Slack xoxc/xoxd | `.mcp.json` | Read Slack DMs/channels |
| Todoist API token | `~/.claude.json` (mcpServers.todoist) | Check tasks |
| Jira credentials | `~/.claude.json` (mcpServers.atlassian) | Check issues |
| MS365 bearer | `~/.claude.json` (mcpServers.ms365) | Calendar + email |
| Slack self user ID | `SLACK_SELF_USER_ID` env var | Filter own messages |

### 4. Test with dry run

```bash
cd tools/proactive
source venv/bin/activate
python heartbeat.py --dry-run
```

This scores all events but does not send notifications or update state.

### 5. Set up LaunchAgent (macOS)

Create `~/Library/LaunchAgents/com.secondbrain.proactive-heartbeat.plist`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.secondbrain.proactive-heartbeat</string>
    <key>ProgramArguments</key>
    <array>
        <string>/path/to/second-brain/tools/proactive/venv/bin/python</string>
        <string>/path/to/second-brain/tools/proactive/heartbeat.py</string>
    </array>
    <key>StartInterval</key>
    <integer>300</integer>
    <key>StandardOutPath</key>
    <string>/tmp/proactive-heartbeat.out</string>
    <key>StandardErrorPath</key>
    <string>/tmp/proactive-heartbeat.err</string>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <false/>
</dict>
</plist>
```

Load it:

```bash
launchctl load ~/Library/LaunchAgents/com.secondbrain.proactive-heartbeat.plist
```

### 6. Verify it's running

```bash
# Check launchd status
launchctl list | grep proactive

# Check the log
tail -f tools/proactive/heartbeat.log
```

## Muting and Suppression

### Inline mute (Telegram)
Each notification includes a "Mute 24h" button. Pressing it writes to `.sync-state/feedback.jsonl`.

### FOCUS.json suppress
Skills can add suppress patterns to FOCUS.json:
```json
{
  "suppress": [
    {"pattern": "newsletter", "until": "2026-03-20T00:00:00Z"}
  ]
}
```

## Optional: Claude Escalation

The `escalate.py` module can invoke `claude -p` to draft contextual responses for high-priority events. This is opt-in and costs per invocation. The v3 heartbeat (heartbeat.py) does NOT use escalation by default - it runs zero-cost deterministic scoring only.

To enable escalation, integrate `escalate.py` into your own workflow or extend `heartbeat.py`.

## Disabling Checkers

To disable a checker you do not need, simply remove its import line from `heartbeat.py`. For example, to disable WhatsApp monitoring:

```python
# from checkers.whatsapp_checker import WhatsAppChecker  # noqa: F401
```
