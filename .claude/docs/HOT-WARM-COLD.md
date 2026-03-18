# Hot/Warm/Cold Tiered Storage Architecture

## Overview

The Second Brain uses a three-tier storage architecture to manage context window limits as content grows. Each tier serves a specific purpose in balancing immediate access with comprehensive storage.

## Tier Definitions

### HOT Tier (~15-20KB) - Always Loaded
**Location:** `/hot/`
**Purpose:** Core identity, goals, and critical summaries loaded at every session start.

| File | Content | Size Target |
|------|---------|-------------|
| `IDENTITY.md` | Who the user is, role, company, communication style | ~2KB |
| `GOALS.md` | Current priorities, quarterly focus | ~2KB |
| `REFERENCE.md` | Static: IDs, phones, addresses, accounts | ~2KB |
| `TEAM.md` | Direct reports: name, role, current focus (2 lines each) | ~1.5KB |
| `KEY-PEOPLE.md` | Family + top contacts (1 line each) | ~0.5KB |
| `ACTIVE-PROJECTS.md` | Project list with status (not full details) | ~1KB |
| `URGENT.md` | Action items due this week | ~1KB |

**Rule:** If HOT exceeds 25KB, content must be condensed or moved to WARM.

### WARM Tier (~200KB) - Loaded on Relevance
**Location:** `/warm/`
**Purpose:** Full details, recent content, loaded when specific context is needed.

| Folder | Content | Retention |
|--------|---------|-----------|
| `people/` | Full person files | Until 6 months inactive |
| `projects/` | Full project details | Until completed |
| `decisions/` | Active/recent decisions | Until implemented |
| `meetings/` | Meeting notes | Last 6 weeks |
| `sessions/` | Session logs | Last 2 weeks |
| `action-items/` | URGENT, NEXT-WEEK | Current items |
| `action-queue/` | Pending proactive actions | Until processed |
| `content/` | Social media drafts | Until published or discarded |
| `personal/` | Travel, active matters | While relevant |
| `context/` | Detailed context files | Ongoing |
| `drafts/` | Queued messages | Until sent or discarded |

**Rule:** Skills search WARM after HOT when detailed context is needed.

### COLD Tier - Archive (Never Deleted)
**Location:** `/cold/`
**Purpose:** Historical archive, searchable as fallback, never deleted.

| Folder | Content |
|--------|---------|
| `INDEX.md` | Master list of all archived content |
| `summaries/` | 1-paragraph summaries of archived content |
| `meetings/YYYY-MM/` | Archived meetings organized by month |
| `sessions/` | Archived session logs |
| `projects/` | Completed projects |
| `decisions/` | Implemented/closed decisions |
| `people/` | Long-inactive contacts |

**Rule:** Full original file preserved + summary created for quick reference.

## Archival Thresholds

| Content Type | Threshold | Destination |
|--------------|-----------|-------------|
| Meetings | 6+ weeks old | `cold/meetings/YYYY-MM/` |
| Sessions | 2+ weeks old | `cold/sessions/` |
| People | 6+ months no interaction | `cold/people/` |
| Decisions | Implemented/closed | `cold/decisions/` |
| Projects | Completed | `cold/projects/` |

## Search Behavior

1. **Default:** Skills search HOT first (always loaded)
2. **Detailed lookup:** Load relevant WARM files when context needed
3. **Fallback:** Search COLD only when answer not found in HOT/WARM

## Regular Maintenance (organize-brain skill)

1. **Check WARM** for stale content meeting thresholds
2. **Propose archival list** to user for approval
3. **Execute approved moves** to COLD
4. **Create summaries** for archived files
5. **Update cold/INDEX.md** with new entries
6. **Refresh HOT summaries** with current state

## Compaction Strategy

When archiving to COLD:
1. **Keep full original file** in appropriate cold subfolder
2. **Create 1-paragraph summary** in `cold/summaries/[filename]-summary.md`
3. **Update INDEX.md** with entry: date, original path, new path, summary

## File Movement

Use `git mv` to preserve history:
```bash
git mv warm/meetings/WEEK-2025-12-15.md cold/meetings/2025-12/
```

## Important Notes

- **HOT stays light** - resist adding detail; link to WARM instead
- **Nothing is deleted** - COLD is archive, not trash
- **Summaries enable search** - 1-paragraph summaries make cold content findable
