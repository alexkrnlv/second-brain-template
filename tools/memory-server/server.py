#!/usr/bin/env python3
"""Fragment Memory MCP Server for Second Brain.

Exposes 10 tools for structured, searchable, self-maintaining long-term memory.
Runs via: uv run --directory tools/memory-server server.py
"""

from __future__ import annotations

import json
import logging
import sys

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool

import db

logging.basicConfig(level=logging.INFO, stream=sys.stderr)
log = logging.getLogger("memory-server")

server = Server("memory")


def _conn():
    return db.get_db()


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="memory_remember",
            description="Store a new memory fragment (1-3 sentences). Deduplicates automatically.",
            inputSchema={
                "type": "object",
                "properties": {
                    "content": {"type": "string", "description": "The memory to store (1-3 sentences)"},
                    "type": {
                        "type": "string",
                        "enum": ["fact", "decision", "error", "preference", "procedure", "relation"],
                        "description": "Fragment type",
                    },
                    "topic": {"type": "string", "description": "Grouping key (e.g. 'project-x', 'jira', 'hiring')"},
                    "keywords": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Keywords for search",
                    },
                    "importance": {
                        "type": "number",
                        "description": "0.0-1.0, defaults by type. Higher = slower decay.",
                    },
                    "source": {"type": "string", "description": "Where this came from (session, email, meeting, etc.)"},
                },
                "required": ["content", "type"],
            },
        ),
        Tool(
            name="memory_recall",
            description="Search memory fragments by keyword. Uses FTS5 full-text search with structured fallback.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query (keywords)"},
                    "type": {
                        "type": "string",
                        "enum": ["fact", "decision", "error", "preference", "procedure", "relation"],
                        "description": "Filter by fragment type",
                    },
                    "topic": {"type": "string", "description": "Filter by topic"},
                    "limit": {"type": "integer", "description": "Max results (default 10)"},
                },
                "required": ["query"],
            },
        ),
        Tool(
            name="memory_context",
            description="Load core memory fragments for session start. Returns top fragments by utility score within a token budget.",
            inputSchema={
                "type": "object",
                "properties": {
                    "token_budget": {"type": "integer", "description": "Max tokens (~40 chars each). Default 2000."},
                    "type": {"type": "string", "description": "Filter by fragment type"},
                    "topic": {"type": "string", "description": "Filter by topic"},
                },
            },
        ),
        Tool(
            name="memory_reflect",
            description="Extract and store fragments from a session summary. Automatically classifies each sentence by type.",
            inputSchema={
                "type": "object",
                "properties": {
                    "session_summary": {"type": "string", "description": "Multi-sentence session summary to decompose into fragments"},
                    "session_id": {"type": "string", "description": "Session ID for tracking"},
                    "source": {"type": "string", "description": "Source label (default: session)"},
                },
                "required": ["session_summary"],
            },
        ),
        Tool(
            name="memory_forget",
            description="Delete a memory fragment by ID.",
            inputSchema={
                "type": "object",
                "properties": {
                    "fragment_id": {"type": "string", "description": "UUID of the fragment to delete"},
                },
                "required": ["fragment_id"],
            },
        ),
        Tool(
            name="memory_amend",
            description="Update a fragment's content. Old version gets superseded_by link to preserve history.",
            inputSchema={
                "type": "object",
                "properties": {
                    "fragment_id": {"type": "string", "description": "UUID of the fragment to amend"},
                    "new_content": {"type": "string", "description": "Updated content"},
                },
                "required": ["fragment_id", "new_content"],
            },
        ),
        Tool(
            name="memory_link",
            description="Create a relationship between two fragments.",
            inputSchema={
                "type": "object",
                "properties": {
                    "from_id": {"type": "string", "description": "Source fragment UUID"},
                    "to_id": {"type": "string", "description": "Target fragment UUID"},
                    "link_type": {
                        "type": "string",
                        "enum": ["caused_by", "resolved_by", "supersedes", "related_to"],
                        "description": "Relationship type",
                    },
                },
                "required": ["from_id", "to_id", "link_type"],
            },
        ),
        Tool(
            name="memory_stats",
            description="Return memory store statistics: counts by type, tier, topic; average importance; DB size.",
            inputSchema={"type": "object", "properties": {}},
        ),
        Tool(
            name="memory_consolidate",
            description="Run maintenance: decay importance, tier transitions, auto-anchor promotion, dedup, staleness detection.",
            inputSchema={
                "type": "object",
                "properties": {
                    "aggressive": {
                        "type": "boolean",
                        "description": "If true, use lower threshold for deletion (0.05 vs 0.1)",
                    },
                },
            },
        ),
        Tool(
            name="memory_rebuild_fts",
            description="Rebuild the FTS5 full-text search index. Use if search returns no results despite fragments existing.",
            inputSchema={"type": "object", "properties": {}},
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    conn = _conn()
    try:
        if name == "memory_remember":
            result = db.remember(
                conn,
                content=arguments["content"],
                type=arguments.get("type", "fact"),
                topic=arguments.get("topic"),
                keywords=arguments.get("keywords"),
                importance=arguments.get("importance"),
                source=arguments.get("source"),
            )
        elif name == "memory_recall":
            result = db.recall(
                conn,
                query=arguments["query"],
                type=arguments.get("type"),
                topic=arguments.get("topic"),
                limit=arguments.get("limit", 10),
            )
        elif name == "memory_context":
            result = db.context(
                conn,
                token_budget=arguments.get("token_budget", 2000),
                type=arguments.get("type"),
                topic=arguments.get("topic"),
            )
        elif name == "memory_reflect":
            result = db.reflect(
                conn,
                session_summary=arguments["session_summary"],
                session_id=arguments.get("session_id"),
                source=arguments.get("source", "session"),
            )
        elif name == "memory_forget":
            result = db.forget(conn, fragment_id=arguments["fragment_id"])
        elif name == "memory_amend":
            result = db.amend(
                conn,
                fragment_id=arguments["fragment_id"],
                new_content=arguments["new_content"],
            )
        elif name == "memory_link":
            result = db.link(
                conn,
                from_id=arguments["from_id"],
                to_id=arguments["to_id"],
                link_type=arguments["link_type"],
            )
        elif name == "memory_stats":
            result = db.stats(conn)
        elif name == "memory_consolidate":
            result = db.consolidate(conn, aggressive=arguments.get("aggressive", False))
        elif name == "memory_rebuild_fts":
            result = db.rebuild_fts(conn)
        else:
            result = {"error": f"Unknown tool: {name}"}

        return [TextContent(type="text", text=json.dumps(result, indent=2, default=str))]
    except Exception as e:
        log.error("Tool %s failed: %s", name, e, exc_info=True)
        return [TextContent(type="text", text=json.dumps({"error": str(e)}))]
    finally:
        conn.close()


async def main():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
