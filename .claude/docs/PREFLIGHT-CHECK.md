# Preflight MCP Connectivity Check

**IMPORTANT:** This section must be executed as **Step 0** (before any other step) in every skill/command that uses MCP tools. If a command already has a "Step 0", insert this BEFORE it and renumber.

## Preflight Check Procedure

Before executing ANY command logic, verify that all required MCP servers are connected and responding. This prevents half-completed runs where data sources silently fail.

### Step 0: Verify MCP Connectivity

Run a lightweight probe against each MCP server the command will use. Use the table below to determine which servers to check based on the command.

#### Server -> Probe Mapping

| Server | Probe Call | Success Criteria |
|--------|-----------|-----------------|
| **ms365** | `mcp__ms365__outlook_email_search` with `limit: 1` | Returns without error |
| **slack** | `mcp__claude_ai_Slack__slack_search_channels` or `mcp__slack__channels_list` with `limit: 1` | Returns data |
| **todoist** | `mcp__todoist__todoist_task_get` with `filter: "today"` | Returns task list or empty |
| **atlassian** | `mcp__atlassian__jira_search` with `jql: "project IS NOT EMPTY"`, `limit: 1` | Returns without error |
| **fireflies** | `mcp__fireflies__fireflies_get_user` | Returns user info |
| **imap** | `mcp__imap__imap_list_accounts` | Returns accounts array |
| **telegram** | `mcp__telegram__tg_dialogs` | Returns chat data |
| **whatsapp** | `mcp__whatsapp__list_chats` with `limit: 1` | Returns chat data |
| **icloud-calendar** | `mcp__icloud-calendar__get_calendar_events_from_icloud` with today's date range | Returns events or empty |
| **brave-search** | `mcp__brave-search__brave_web_search` with `query: "test"`, `count: 1` | Returns result |
| **chrome-devtools** | `mcp__chrome-devtools__list_pages` | Returns page list |
| **memory** | `mcp__memory__memory_stats` | Returns stats (optional server) |

#### Command -> Required Servers

| Command | Required Servers |
|---------|-----------------|
| `/start-day` | todoist + all connected messaging/email/calendar servers |
| `/end-day` | todoist + all connected messaging/email servers |
| `/check-in` | todoist + email + slack + project management (if available) |
| `/process-inbox` | todoist |
| `/prep-meeting` | calendar + todoist + email (if available) + project management (if available) |
| `/find-time` | calendar |
| `/follow-up` | todoist + email + messaging (at least one) |
| `/draft-reply` | email or messaging (at least one) |
| `/send-update` | messaging (at least one: slack, email, telegram, whatsapp) |
| `/weekly-report` | todoist + email + project management (if available) |
| `/plan-week` | todoist + calendar + messaging |
| `/organize-brain` | todoist |
| `/finish-session` | todoist |
| `/daily-post` | fireflies (non-blocking, can work without) |
| `/review-actions` | todoist + messaging (at least one) |

#### Execution Logic

1. **Run all probes in parallel** for the command's required servers.
2. **If ALL pass:** Print `Preflight check passed - [N] MCP servers connected` and proceed to Step 1.
3. **If ANY fail - STOP IMMEDIATELY. Do NOT proceed to any subsequent step.**
   - Print which servers failed: `Preflight check FAILED - [server1], [server2] not responding`
   - **For ms365 failure only:** Attempt ONE recovery:
     - Run `bash scripts/refresh-ms365-token.sh` (if the script exists)
     - Re-probe ms365 after refresh. If still failing, STOP.
   - **For any server failure (including after recovery attempt):** STOP and tell the user:
     ```
     Cannot proceed - the following MCP servers are not responding:
     - [server]: [error message]

     Possible fixes:
     - Restart Claude Code to reload MCP servers
     - Check ~/.claude.json for configuration issues
     - For IMAP: run imap_connect with the account ID
     ```
   - **Do NOT continue with partial data.** A half-run is worse than no run - it creates incomplete session state and misses action items. This is a HARD STOP - no exceptions, no "best effort", no skipping the failed server.

#### Deferred Tool Loading

Some MCP tools may be deferred and need loading via `ToolSearch` before they can be called. During the preflight check:

1. Use `ToolSearch` with `select:mcp__[server]__[probe_tool]` to load each required tool.
2. If `ToolSearch` returns "No matching deferred tools found", the server is not configured or failed to start - treat as a failure.
3. Only after successful `ToolSearch` loading, run the actual probe call.

#### IMAP Special Case

The IMAP server requires explicit connection per account. After confirming `imap_list_accounts` works, also run `imap_connect` for each account that will be used in the command.
