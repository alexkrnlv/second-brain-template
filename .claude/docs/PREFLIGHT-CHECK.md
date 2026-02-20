# Preflight Check

This document defines how to verify MCP connectivity before running commands.

## How It Works

1. Read `.sync-state/sessions.json` → `connected_services` array
2. For each service listed, use `ToolSearch` to load its probe tool
3. Run a lightweight test call for each service
4. Report results

## Service Probes

| Service | ToolSearch Query | Probe Call | Success Criteria |
|---------|-----------------|------------|------------------|
| **Todoist** | `+todoist task` | `todoist_task_get` with filter `today` | Returns without error |
| **Telegram** | `+telegram dialog` | `tg_dialogs` | Returns dialog list |
| **Gmail (IMAP)** | `+imap email` | `imap_get_latest_emails` limit 1 | Returns email(s) |
| **Google Calendar** | `+icloud calendar` | `get_my_icloud_calendars` | Returns calendar list |
| **Brave Search** | `+brave search` | `brave_web_search` with query `"test"`, count 1 | Returns results |
| **Chrome DevTools** | `+chrome devtools` | `mcp__chrome-devtools__list_pages` | Returns page list (requires Chrome open) |

## Failure Handling

- If a service fails → report which service and error
- **Do NOT stop the entire command** — continue with working services
- Note failed services in the session log
- The user may need to re-authenticate or restart the MCP server

## Connected Services

The `connected_services` array in sessions.json is populated during onboarding.
Only services listed there will be tested. Example:

```json
{
  "connected_services": ["todoist", "telegram", "gmail", "google_calendar", "brave_search", "chrome_devtools"]
}
```
