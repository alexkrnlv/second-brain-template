# Fragment Memory Server

Optional MCP server that provides structured, searchable long-term memory for Second Brain.

## What It Does

Stores atomic memory fragments (1-3 sentences each) in a SQLite database with FTS5 full-text search. Fragments have types, importance scores, and automatic decay. The system deduplicates by content hash and maintains link relationships between fragments.

## Setup

### Prerequisites
- Python 3.10+
- `uv` package manager (install: `curl -LsSf https://astral.sh/uv/install.sh | sh`)
- `mcp` Python package

### Install Dependencies

```bash
cd tools/memory-server
uv pip install mcp
```

### Configure MCP Server

Add to your `~/.claude.json` (or `.mcp.json` in the project root):

```json
{
  "mcpServers": {
    "memory": {
      "type": "stdio",
      "command": "uv",
      "args": ["run", "--directory", "/path/to/second-brain/tools/memory-server", "server.py"]
    }
  }
}
```

Replace `/path/to/second-brain` with your actual repo path.

### Verify

Restart Claude Code and check that `memory_stats` returns data:
```
Can you run memory_stats?
```

## Fragment Types

| Type | Default Importance | Decays? | Use For |
|------|-------------------|---------|---------|
| fact | 0.5 | Yes | General facts about people, projects, systems |
| decision | 0.7 | Yes | Choices made with reasoning |
| error | 0.8 | No | Mistakes and fixes (never forgotten) |
| preference | 0.9 | No | User preferences (never forgotten) |
| procedure | 0.6 | Yes | How to do things, steps, commands |
| relation | 0.5 | Yes | Relationships between people, systems, concepts |

## Tools

- `memory_remember` - Store a new fragment
- `memory_recall` - Search by keyword (FTS5)
- `memory_context` - Load top fragments by utility score
- `memory_reflect` - Extract fragments from a session summary
- `memory_forget` - Delete a fragment
- `memory_amend` - Update content (preserves history)
- `memory_link` - Link two fragments
- `memory_stats` - Database statistics
- `memory_consolidate` - Run maintenance (decay, dedup, tier transitions)
- `memory_rebuild_fts` - Rebuild search index

## Database

The database is stored at `tools/memory-server/memory.db` (gitignored). It auto-creates on first use.

Set `MEMORY_DB_PATH` environment variable to use a custom location.
