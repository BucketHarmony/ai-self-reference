-- v1_initial.sql: Initial database schema for DMN system
-- Run this on first initialization

-- Enable foreign keys (important for SQLite)
PRAGMA foreign_keys = ON;

-- memories table
CREATE TABLE IF NOT EXISTS memories (
    id TEXT PRIMARY KEY,
    content TEXT NOT NULL,
    summary TEXT,
    memory_type TEXT NOT NULL CHECK(memory_type IN ('working', 'short_term', 'long_term', 'semantic')),
    importance INTEGER DEFAULT 5 CHECK(importance BETWEEN 0 AND 10),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    source TEXT,
    session_id TEXT,

    FOREIGN KEY (session_id) REFERENCES sessions(id) ON DELETE SET NULL
);

-- memory_tags table (many-to-many)
CREATE TABLE IF NOT EXISTS memory_tags (
    memory_id TEXT NOT NULL,
    tag TEXT NOT NULL,

    PRIMARY KEY (memory_id, tag),
    FOREIGN KEY (memory_id) REFERENCES memories(id) ON DELETE CASCADE
);

-- memory_entities table
CREATE TABLE IF NOT EXISTS memory_entities (
    memory_id TEXT NOT NULL,
    entity_name TEXT NOT NULL,
    entity_type TEXT NOT NULL,

    PRIMARY KEY (memory_id, entity_name),
    FOREIGN KEY (memory_id) REFERENCES memories(id) ON DELETE CASCADE
);

-- memory_links table (relationships between memories)
CREATE TABLE IF NOT EXISTS memory_links (
    source_memory_id TEXT NOT NULL,
    target_memory_id TEXT NOT NULL,
    link_type TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (source_memory_id, target_memory_id, link_type),
    FOREIGN KEY (source_memory_id) REFERENCES memories(id) ON DELETE CASCADE,
    FOREIGN KEY (target_memory_id) REFERENCES memories(id) ON DELETE CASCADE
);

-- sessions table
CREATE TABLE IF NOT EXISTS sessions (
    id TEXT PRIMARY KEY,
    started_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ended_at TIMESTAMP,
    message_count INTEGER DEFAULT 0,
    title TEXT,
    emotional_summary TEXT
);

-- agent_state table (singleton)
CREATE TABLE IF NOT EXISTS agent_state (
    id INTEGER PRIMARY KEY CHECK (id = 1),

    -- Emotional state
    energy REAL DEFAULT 0.5 CHECK(energy BETWEEN 0.0 AND 1.0),
    valence REAL DEFAULT 0.5 CHECK(valence BETWEEN 0.0 AND 1.0),
    focus REAL DEFAULT 0.5 CHECK(focus BETWEEN 0.0 AND 1.0),

    -- Loop tracking
    last_meso_loop TIMESTAMP,
    last_macro_loop TIMESTAMP,
    meso_loop_count INTEGER DEFAULT 0,
    macro_loop_count INTEGER DEFAULT 0,

    -- Counters
    conversation_count INTEGER DEFAULT 0,
    total_memories INTEGER DEFAULT 0,

    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Initialize agent_state with default values
INSERT OR IGNORE INTO agent_state (id, updated_at)
VALUES (1, CURRENT_TIMESTAMP);
