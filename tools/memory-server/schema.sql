-- Fragment Memory Schema for Second Brain
-- SQLite + FTS5

-- Fragments: atomic memory units (1-3 sentences each)
CREATE TABLE IF NOT EXISTS fragments (
    id TEXT PRIMARY KEY,
    content TEXT NOT NULL,
    type TEXT NOT NULL CHECK(type IN ('fact', 'decision', 'error', 'preference', 'procedure', 'relation')),
    topic TEXT,
    keywords TEXT,
    importance REAL DEFAULT 0.5,
    access_count INTEGER DEFAULT 0,
    is_anchor BOOLEAN DEFAULT 0,
    content_hash TEXT NOT NULL,
    superseded_by TEXT,
    created_at TEXT NOT NULL,
    last_accessed TEXT,
    ttl_tier TEXT DEFAULT 'warm' CHECK(ttl_tier IN ('hot', 'warm', 'cold')),
    source TEXT,
    session_id TEXT
);

-- Full-text search index
CREATE VIRTUAL TABLE IF NOT EXISTS fragments_fts USING fts5(
    content, topic, keywords,
    content='fragments',
    content_rowid='rowid'
);

-- Triggers to keep FTS in sync
CREATE TRIGGER IF NOT EXISTS fragments_ai AFTER INSERT ON fragments BEGIN
    INSERT INTO fragments_fts(rowid, content, topic, keywords)
    VALUES (new.rowid, new.content, new.topic, new.keywords);
END;

CREATE TRIGGER IF NOT EXISTS fragments_ad AFTER DELETE ON fragments BEGIN
    INSERT INTO fragments_fts(fragments_fts, rowid, content, topic, keywords)
    VALUES ('delete', old.rowid, old.content, old.topic, old.keywords);
END;

CREATE TRIGGER IF NOT EXISTS fragments_au AFTER UPDATE ON fragments BEGIN
    INSERT INTO fragments_fts(fragments_fts, rowid, content, topic, keywords)
    VALUES ('delete', old.rowid, old.content, old.topic, old.keywords);
    INSERT INTO fragments_fts(rowid, content, topic, keywords)
    VALUES (new.rowid, new.content, new.topic, new.keywords);
END;

-- Fragment links (causal relationships)
CREATE TABLE IF NOT EXISTS fragment_links (
    id TEXT PRIMARY KEY,
    from_id TEXT NOT NULL REFERENCES fragments(id) ON DELETE CASCADE,
    to_id TEXT NOT NULL REFERENCES fragments(id) ON DELETE CASCADE,
    link_type TEXT NOT NULL CHECK(link_type IN ('caused_by', 'resolved_by', 'supersedes', 'related_to')),
    created_at TEXT NOT NULL
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_fragments_type ON fragments(type);
CREATE INDEX IF NOT EXISTS idx_fragments_topic ON fragments(topic);
CREATE INDEX IF NOT EXISTS idx_fragments_importance ON fragments(importance);
CREATE INDEX IF NOT EXISTS idx_fragments_ttl ON fragments(ttl_tier);
CREATE INDEX IF NOT EXISTS idx_fragments_hash ON fragments(content_hash);
CREATE INDEX IF NOT EXISTS idx_fragments_accessed ON fragments(last_accessed);
CREATE INDEX IF NOT EXISTS idx_fragments_superseded ON fragments(superseded_by);
CREATE INDEX IF NOT EXISTS idx_links_from ON fragment_links(from_id);
CREATE INDEX IF NOT EXISTS idx_links_to ON fragment_links(to_id);
