# Session Rotation Rule

When updating `.sync-state/sessions.json` at the end of any session, follow this exact procedure:

## Rotation Steps

1. **Read** the current `sessions.json`
2. **Rotate history** - shift each session down one slot:
   - `sixth_last_session` -> `seventh_last_session`
   - `fifth_last_session` -> `sixth_last_session`
   - `fourth_last_session` -> `fifth_last_session`
   - `third_last_session` -> `fourth_last_session`
   - `second_last_session` -> `third_last_session`
   - `last_session` -> `second_last_session`
3. **Set `last_session`** to the new session data
4. **Set `current_session`** to `null`
5. **Keep max 7 historical sessions** - drop anything older than `seventh_last_session`
6. **Preserve untouched:** `data_pull_history`, `session_types`, and any other top-level keys

## Critical: Unique Keys Only

JSON does not allow duplicate keys. If two keys have the same name, only the last one survives parsing - **data is silently lost**.

Every session slot MUST have a unique key name:
- `last_session`
- `second_last_session`
- `third_last_session`
- `fourth_last_session`
- `fifth_last_session`
- `sixth_last_session`
- `seventh_last_session`

**Never** create two keys with the same name (e.g., two `third_last_session` entries).

## For start-day (session in progress)

Start-day sets `current_session` but does NOT rotate history yet - it hasn't ended. The rotation happens when the session ends (via finish-session or end-day).

## Example

Before (2 sessions in history):
```json
{
  "current_session": null,
  "last_session": { "id": "session-B" },
  "second_last_session": { "id": "session-A" },
  "data_pull_history": {},
  "session_types": {}
}
```

After finishing session-C:
```json
{
  "current_session": null,
  "last_session": { "id": "session-C" },
  "second_last_session": { "id": "session-B" },
  "third_last_session": { "id": "session-A" },
  "data_pull_history": {},
  "session_types": {}
}
```
