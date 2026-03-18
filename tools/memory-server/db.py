"""Core database operations for the fragment memory store.

Shared by:
- server.py (MCP server, exposed as tools to Claude Code)
- proactive layer (direct import for zero-overhead reads/writes)
"""

from __future__ import annotations

import hashlib
import math
import os
import sqlite3
import uuid
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any

SCHEMA_PATH = Path(__file__).parent / "schema.sql"
DEFAULT_DB_PATH = Path(__file__).parent / "memory.db"

# Default importance by fragment type
TYPE_DEFAULTS: dict[str, float] = {
    "fact": 0.5,
    "decision": 0.7,
    "error": 0.8,
    "preference": 0.9,
    "procedure": 0.6,
    "relation": 0.5,
}

# Types that never decay
PERMANENT_TYPES = {"error", "preference"}

# Decay rate per day for non-permanent types
DECAY_RATE = 0.995


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _content_hash(content: str) -> str:
    normalized = " ".join(content.lower().split())
    return hashlib.sha256(normalized.encode()).hexdigest()


def get_db(db_path: str | Path | None = None) -> sqlite3.Connection:
    """Get a database connection, initializing schema if needed."""
    path = Path(db_path) if db_path else Path(os.environ.get("MEMORY_DB_PATH", str(DEFAULT_DB_PATH)))
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    # Initialize schema
    schema = SCHEMA_PATH.read_text()
    conn.executescript(schema)
    return conn


def rebuild_fts(conn: sqlite3.Connection) -> dict[str, Any]:
    """Rebuild the FTS5 index from the fragments table."""
    conn.execute("DELETE FROM fragments_fts")
    conn.execute("""
        INSERT INTO fragments_fts(rowid, content, topic, keywords)
        SELECT rowid, content, topic, keywords FROM fragments
        WHERE superseded_by IS NULL
    """)
    conn.commit()
    count = conn.execute("SELECT COUNT(*) as c FROM fragments_fts").fetchone()["c"]
    return {"action": "fts_rebuilt", "indexed_fragments": count}


def remember(
    conn: sqlite3.Connection,
    content: str,
    type: str = "fact",
    topic: str | None = None,
    keywords: list[str] | None = None,
    importance: float | None = None,
    source: str | None = None,
    session_id: str | None = None,
) -> dict[str, Any]:
    """Store a new fragment. Dedup: if identical content exists, bump access_count."""
    if type not in TYPE_DEFAULTS:
        raise ValueError(f"Invalid type: {type}. Must be one of: {list(TYPE_DEFAULTS.keys())}")

    ch = _content_hash(content)
    imp = importance if importance is not None else TYPE_DEFAULTS[type]
    kw = ",".join(keywords) if keywords else None
    now = _now_iso()

    # Dedup check
    existing = conn.execute(
        "SELECT id, access_count FROM fragments WHERE content_hash = ? AND superseded_by IS NULL",
        (ch,),
    ).fetchone()

    if existing:
        conn.execute(
            "UPDATE fragments SET access_count = access_count + 1, last_accessed = ? WHERE id = ?",
            (now, existing["id"]),
        )
        conn.commit()
        return {"id": existing["id"], "action": "dedup_bumped", "access_count": existing["access_count"] + 1}

    fid = str(uuid.uuid4())
    conn.execute(
        """INSERT INTO fragments (id, content, type, topic, keywords, importance,
           access_count, is_anchor, content_hash, created_at, last_accessed, source, session_id)
           VALUES (?, ?, ?, ?, ?, ?, 0, 0, ?, ?, ?, ?, ?)""",
        (fid, content, type, topic, kw, imp, ch, now, now, source, session_id),
    )
    conn.commit()
    return {"id": fid, "action": "created", "type": type, "importance": imp}


def recall(
    conn: sqlite3.Connection,
    query: str,
    type: str | None = None,
    topic: str | None = None,
    limit: int = 10,
) -> list[dict[str, Any]]:
    """Search fragments via FTS5, falling back to structured query."""
    now = _now_iso()
    results = []

    # Phase 1: FTS5 search
    fts_query = query.replace('"', '""')
    sql = """
        SELECT f.*, fts.rank
        FROM fragments_fts fts
        JOIN fragments f ON f.rowid = fts.rowid
        WHERE fragments_fts MATCH ?
          AND f.superseded_by IS NULL
    """
    params: list[Any] = [fts_query]

    if type:
        sql += " AND f.type = ?"
        params.append(type)
    if topic:
        sql += " AND f.topic = ?"
        params.append(topic)

    sql += " ORDER BY fts.rank LIMIT ?"
    params.append(limit)

    try:
        rows = conn.execute(sql, params).fetchall()
        results = [dict(r) for r in rows]
    except sqlite3.OperationalError:
        results = []

    # Phase 2: structured fallback if FTS returned few results
    if len(results) < 3:
        sql2 = "SELECT * FROM fragments WHERE superseded_by IS NULL"
        params2: list[Any] = []

        if type:
            sql2 += " AND type = ?"
            params2.append(type)
        if topic:
            sql2 += " AND topic = ?"
            params2.append(topic)

        words = query.split()
        if words:
            conditions = []
            for word in words[:5]:
                conditions.append("(content LIKE ? OR keywords LIKE ?)")
                params2.extend([f"%{word}%", f"%{word}%"])
            sql2 += " AND (" + " OR ".join(conditions) + ")"

        sql2 += " ORDER BY importance DESC LIMIT ?"
        params2.append(limit)

        fallback_rows = conn.execute(sql2, params2).fetchall()
        existing_ids = {r["id"] for r in results}
        for r in fallback_rows:
            if r["id"] not in existing_ids:
                results.append(dict(r))

    # Update access_count and last_accessed for returned fragments
    if results:
        ids = [r["id"] for r in results[:limit]]
        placeholders = ",".join("?" for _ in ids)
        conn.execute(
            f"UPDATE fragments SET access_count = access_count + 1, last_accessed = ? WHERE id IN ({placeholders})",
            [now] + ids,
        )
        conn.commit()

    return results[:limit]


def context(
    conn: sqlite3.Connection,
    token_budget: int = 2000,
    type: str | None = None,
    topic: str | None = None,
) -> list[dict[str, Any]]:
    """Load core memory fragments by utility score within a token budget."""
    now = datetime.now(timezone.utc)

    sql = "SELECT * FROM fragments WHERE superseded_by IS NULL"
    params: list[Any] = []

    if type:
        sql += " AND type = ?"
        params.append(type)
    if topic:
        sql += " AND topic = ?"
        params.append(topic)

    rows = conn.execute(sql, params).fetchall()

    # Score: importance * (1 + ln(access_count + 1)) * recency_factor
    scored = []
    for row in rows:
        r = dict(row)
        access_boost = 1 + math.log(r["access_count"] + 1)

        last = r.get("last_accessed") or r["created_at"]
        try:
            last_dt = datetime.fromisoformat(last)
            days_ago = max(0, (now - last_dt).total_seconds() / 86400)
        except (ValueError, TypeError):
            days_ago = 90
        recency = max(0.4, 1.0 - (days_ago / 225))

        utility = r["importance"] * access_boost * recency
        r["_utility"] = utility
        scored.append(r)

    scored.sort(key=lambda x: x["_utility"], reverse=True)

    selected = []
    chars_used = 0
    char_budget = token_budget * 40

    for r in scored:
        frag_chars = len(r["content"]) + 50
        if chars_used + frag_chars > char_budget:
            break
        selected.append(r)
        chars_used += frag_chars

    now_iso = _now_iso()
    if selected:
        ids = [r["id"] for r in selected]
        placeholders = ",".join("?" for _ in ids)
        conn.execute(
            f"UPDATE fragments SET access_count = access_count + 1, last_accessed = ? WHERE id IN ({placeholders})",
            [now_iso] + ids,
        )
        conn.commit()

    for r in selected:
        r.pop("_utility", None)

    return selected


def reflect(
    conn: sqlite3.Connection,
    session_summary: str,
    session_id: str | None = None,
    source: str = "session",
) -> list[dict[str, Any]]:
    """Extract fragments from a session summary and store them."""
    import re

    sentences = re.split(r'(?<=[.!?])\s+', session_summary.strip())
    results = []

    for sentence in sentences:
        sentence = sentence.strip()
        if len(sentence) < 10:
            continue

        lower = sentence.lower()

        # Classify by heuristics
        if any(w in lower for w in ["decided", "agreed", "chose", "approved", "selected"]):
            ftype, imp = "decision", 0.7
        elif any(w in lower for w in ["error", "failed", "bug", "fix", "crash", "broken"]):
            ftype, imp = "error", 0.8
        elif any(w in lower for w in ["always", "never", "prefer", "must", "should not"]):
            ftype, imp = "preference", 0.9
        elif any(w in lower for w in ["deploy", "build", "run", "install", "step", "command"]):
            ftype, imp = "procedure", 0.6
        elif any(w in lower for w in ["depends on", "connects to", "relates to", "reports to", "manages"]):
            ftype, imp = "relation", 0.5
        else:
            ftype, imp = "fact", 0.5

        # Extract keywords
        words = re.findall(r'\b[A-Z][a-z]+\b|\b[a-z]{2,}\b', sentence)
        stopwords = {"the", "and", "for", "that", "this", "with", "from", "are", "was", "were", "has", "have", "been"}
        keywords = [w for w in words if w.lower() not in stopwords][:8]

        result = remember(
            conn,
            content=sentence,
            type=ftype,
            keywords=keywords,
            importance=imp,
            source=source,
            session_id=session_id,
        )
        results.append(result)

    return results


def forget(conn: sqlite3.Connection, fragment_id: str) -> dict[str, Any]:
    """Delete a fragment by ID."""
    row = conn.execute("SELECT id, content FROM fragments WHERE id = ?", (fragment_id,)).fetchone()
    if not row:
        return {"error": f"Fragment {fragment_id} not found"}

    conn.execute("DELETE FROM fragment_links WHERE from_id = ? OR to_id = ?", (fragment_id, fragment_id))
    conn.execute("DELETE FROM fragments WHERE id = ?", (fragment_id,))
    conn.commit()
    return {"deleted": fragment_id, "content": row["content"]}


def amend(
    conn: sqlite3.Connection,
    fragment_id: str,
    new_content: str,
) -> dict[str, Any]:
    """Update a fragment's content, creating a superseded_by trail."""
    old = conn.execute("SELECT * FROM fragments WHERE id = ?", (fragment_id,)).fetchone()
    if not old:
        return {"error": f"Fragment {fragment_id} not found"}

    old = dict(old)
    new_hash = _content_hash(new_content)
    now = _now_iso()

    new_id = str(uuid.uuid4())
    conn.execute(
        """INSERT INTO fragments (id, content, type, topic, keywords, importance,
           access_count, is_anchor, content_hash, created_at, last_accessed, source, session_id)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (new_id, new_content, old["type"], old["topic"], old["keywords"],
         old["importance"], old["access_count"], old["is_anchor"],
         new_hash, now, now, old["source"], old["session_id"]),
    )

    conn.execute("UPDATE fragments SET superseded_by = ? WHERE id = ?", (new_id, fragment_id))
    conn.execute("UPDATE fragment_links SET from_id = ? WHERE from_id = ?", (new_id, fragment_id))
    conn.execute("UPDATE fragment_links SET to_id = ? WHERE to_id = ?", (new_id, fragment_id))

    link_id = str(uuid.uuid4())
    conn.execute(
        "INSERT INTO fragment_links (id, from_id, to_id, link_type, created_at) VALUES (?, ?, ?, 'supersedes', ?)",
        (link_id, new_id, fragment_id, now),
    )

    conn.commit()
    return {"old_id": fragment_id, "new_id": new_id, "action": "amended"}


def link(
    conn: sqlite3.Connection,
    from_id: str,
    to_id: str,
    link_type: str,
) -> dict[str, Any]:
    """Create a relationship between two fragments."""
    valid_types = {"caused_by", "resolved_by", "supersedes", "related_to"}
    if link_type not in valid_types:
        raise ValueError(f"Invalid link_type: {link_type}. Must be one of: {valid_types}")

    for fid in (from_id, to_id):
        if not conn.execute("SELECT 1 FROM fragments WHERE id = ?", (fid,)).fetchone():
            return {"error": f"Fragment {fid} not found"}

    lid = str(uuid.uuid4())
    now = _now_iso()
    conn.execute(
        "INSERT INTO fragment_links (id, from_id, to_id, link_type, created_at) VALUES (?, ?, ?, ?, ?)",
        (lid, from_id, to_id, link_type, now),
    )
    conn.commit()
    return {"link_id": lid, "from": from_id, "to": to_id, "type": link_type}


def stats(conn: sqlite3.Connection) -> dict[str, Any]:
    """Return memory statistics."""
    total = conn.execute("SELECT COUNT(*) as c FROM fragments WHERE superseded_by IS NULL").fetchone()["c"]
    by_type = {}
    for row in conn.execute(
        "SELECT type, COUNT(*) as c FROM fragments WHERE superseded_by IS NULL GROUP BY type"
    ):
        by_type[row["type"]] = row["c"]

    by_tier = {}
    for row in conn.execute(
        "SELECT ttl_tier, COUNT(*) as c FROM fragments WHERE superseded_by IS NULL GROUP BY ttl_tier"
    ):
        by_tier[row["ttl_tier"]] = row["c"]

    by_topic = {}
    for row in conn.execute(
        "SELECT topic, COUNT(*) as c FROM fragments WHERE superseded_by IS NULL AND topic IS NOT NULL GROUP BY topic ORDER BY c DESC LIMIT 20"
    ):
        by_topic[row["topic"]] = row["c"]

    avg_imp = conn.execute(
        "SELECT AVG(importance) as a FROM fragments WHERE superseded_by IS NULL"
    ).fetchone()["a"]

    anchors = conn.execute(
        "SELECT COUNT(*) as c FROM fragments WHERE is_anchor = 1 AND superseded_by IS NULL"
    ).fetchone()["c"]

    links_count = conn.execute("SELECT COUNT(*) as c FROM fragment_links").fetchone()["c"]

    db_path = conn.execute("PRAGMA database_list").fetchone()[2]
    try:
        db_size = Path(db_path).stat().st_size
    except (OSError, TypeError):
        db_size = 0

    return {
        "total_fragments": total,
        "by_type": by_type,
        "by_tier": by_tier,
        "by_topic": by_topic,
        "average_importance": round(avg_imp, 3) if avg_imp else 0,
        "anchor_count": anchors,
        "link_count": links_count,
        "db_size_bytes": db_size,
    }


def consolidate(conn: sqlite3.Connection, aggressive: bool = False) -> dict[str, Any]:
    """Run maintenance: decay, tier transitions, auto-anchor, dedup, staleness."""
    now = datetime.now(timezone.utc)
    report = {
        "decayed": 0,
        "promoted": 0,
        "demoted": 0,
        "deleted": 0,
        "deduped": 0,
        "anchored": 0,
        "stale_flagged": 0,
    }

    rows = conn.execute(
        "SELECT id, type, importance, last_accessed, is_anchor FROM fragments WHERE superseded_by IS NULL"
    ).fetchall()

    for row in rows:
        if row["is_anchor"] or row["type"] in PERMANENT_TYPES:
            continue

        last = row["last_accessed"]
        if not last:
            continue

        try:
            last_dt = datetime.fromisoformat(last)
            days = max(0, (now - last_dt).total_seconds() / 86400)
        except (ValueError, TypeError):
            days = 0

        if days < 1:
            continue

        new_imp = row["importance"] * (DECAY_RATE ** days)

        threshold = 0.05 if aggressive else 0.1
        if new_imp < threshold:
            conn.execute("DELETE FROM fragment_links WHERE from_id = ? OR to_id = ?", (row["id"], row["id"]))
            conn.execute("DELETE FROM fragments WHERE id = ?", (row["id"],))
            report["deleted"] += 1
        else:
            conn.execute("UPDATE fragments SET importance = ? WHERE id = ?", (round(new_imp, 4), row["id"]))
            report["decayed"] += 1

    conn.execute(
        "UPDATE fragments SET ttl_tier = 'hot' WHERE superseded_by IS NULL AND (importance >= 0.8 OR access_count >= 10)"
    )
    report["promoted"] = conn.execute("SELECT changes()").fetchone()[0]

    conn.execute(
        "UPDATE fragments SET ttl_tier = 'cold' WHERE superseded_by IS NULL AND importance < 0.3 AND ttl_tier != 'cold'"
    )
    report["demoted"] = conn.execute("SELECT changes()").fetchone()[0]

    conn.execute(
        "UPDATE fragments SET ttl_tier = 'warm' WHERE superseded_by IS NULL AND importance >= 0.3 AND importance < 0.8 AND access_count < 10 AND ttl_tier != 'warm'"
    )

    conn.execute(
        "UPDATE fragments SET is_anchor = 1 WHERE access_count >= 10 AND is_anchor = 0"
    )
    report["anchored"] = conn.execute("SELECT changes()").fetchone()[0]

    dupes = conn.execute("""
        SELECT content_hash, COUNT(*) as cnt
        FROM fragments
        WHERE superseded_by IS NULL
        GROUP BY content_hash
        HAVING cnt > 1
    """).fetchall()

    for dupe in dupes:
        copies = conn.execute(
            "SELECT id, importance FROM fragments WHERE content_hash = ? AND superseded_by IS NULL ORDER BY importance DESC",
            (dupe["content_hash"],),
        ).fetchall()
        for copy in copies[1:]:
            conn.execute("DELETE FROM fragments WHERE id = ?", (copy["id"],))
            report["deduped"] += 1

    cutoff = (now - timedelta(days=90)).isoformat()
    stale = conn.execute(
        "SELECT COUNT(*) as c FROM fragments WHERE created_at < ? AND access_count < 3 AND superseded_by IS NULL AND is_anchor = 0",
        (cutoff,),
    ).fetchone()["c"]
    report["stale_flagged"] = stale

    conn.commit()
    return report
