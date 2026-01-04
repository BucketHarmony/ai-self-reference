# How to View All Memories and Recordings in DMN

## Quick Commands Reference

### View All Memories
```bash
dmn memory list                    # All recent memories
dmn memory list --type working     # Just conversations
dmn memory list --type short_term  # Just summaries (meso-loop)
dmn memory list --type long_term   # Just insights (macro-loop)
dmn memory list --limit 20         # Limit to 20 most recent
```

### View Statistics
```bash
dmn memory stats    # Counts, conversation stats, emotional state
dmn loop status     # Loop execution history
```

### View Logs (All Recordings)
```bash
# Windows
type data\logs\app.log       # Application activity
type data\logs\audit.log     # Memory operations (detailed)
type data\logs\api.log       # API calls to Claude
type data\logs\error.log     # Errors

# Linux/Mac
cat data/logs/app.log
tail -f data/logs/app.log    # Follow in real-time
```

---

## Current System State

**Database Location**: `E:\code\dmn\data\memories.db`

**Current Statistics**:
- Working memories: 4 (raw conversations)
- Short-term memories: 1 (created by meso-loop)
- Long-term memories: 1 (created by macro-loop)
- Total: 6 memories
- Conversations: 1
- Meso-loops executed: 1
- Macro-loops executed: 1

**Emotional State**:
- Energy: 0.36 (slightly depleted from activity)
- Valence: 0.60 (slightly positive mood)
- Focus: 0.65 (good concentration)

---

## Viewing Audit Log (Complete Recording)

The audit log contains a complete record of every memory operation and state change:

```bash
type data\logs\audit.log
```

**What's recorded in audit.log**:
- Every memory created (with ID, type, source, session)
- Every state update (with reason and new values)
- Every loop execution (with results)
- Timestamps for everything

**Example entries**:
```json
{"timestamp": "2026-01-03T14:19:47", "event_type": "memory_created", "memory_id": "mem_25f666356a4d", "memory_type": "working"}
{"timestamp": "2026-01-03T14:20:05", "event_type": "state_updated", "reason": "conversation", "conversation_count": 1}
{"timestamp": "2026-01-03T14:20:30", "event_type": "memory_created", "memory_id": "mem_6c9a7119e566", "memory_type": "short_term", "source": "meso_loop"}
{"timestamp": "2026-01-03T14:33:08", "event_type": "memory_created", "memory_id": "mem_7b814b56f200", "memory_type": "long_term", "source": "macro_loop"}
```

---

## Direct Database Access

### Using Python
```python
import sqlite3
import json

# Connect
conn = sqlite3.connect('data/memories.db')
cursor = conn.cursor()

# Get all memories
cursor.execute("""
    SELECT id, memory_type, content, importance, created_at
    FROM memories
    ORDER BY created_at DESC
""")

for row in cursor.fetchall():
    mem_id, mem_type, content, importance, created = row
    print(f"[{mem_id}] {mem_type.upper()} (Importance: {importance}/10)")
    print(f"Created: {created}")
    print(f"Content: {content[:100]}...")
    print()

# Get all tags
cursor.execute("SELECT memory_id, tag FROM memory_tags")
tags = {}
for mem_id, tag in cursor.fetchall():
    if mem_id not in tags:
        tags[mem_id] = []
    tags[mem_id].append(tag)

print("Tags:", tags)

# Get memory links (shows how memories are connected)
cursor.execute("SELECT from_memory_id, to_memory_id, link_type FROM memory_links")
for from_id, to_id, link_type in cursor.fetchall():
    print(f"{from_id} --[{link_type}]--> {to_id}")

conn.close()
```

### Using SQLite Command Line (if installed)
```bash
sqlite3 data/memories.db

# List tables
.tables

# View memories
SELECT id, memory_type, LEFT(content, 50) as content
FROM memories
ORDER BY created_at DESC;

# Count by type
SELECT memory_type, COUNT(*)
FROM memories
GROUP BY memory_type;

# View state
SELECT * FROM agent_state;

# Exit
.quit
```

---

## Viewing Specific Memory Details

### By ID
```python
import sqlite3

conn = sqlite3.connect('data/memories.db')
cursor = conn.cursor()

# Get specific memory
memory_id = "mem_7b814b56f200"  # Replace with actual ID
cursor.execute("SELECT * FROM memories WHERE id = ?", (memory_id,))
memory = dict(zip([d[0] for d in cursor.description], cursor.fetchone()))

print("Full Memory:")
print(json.dumps(memory, indent=2, default=str))

# Get tags for this memory
cursor.execute("SELECT tag FROM memory_tags WHERE memory_id = ?", (memory_id,))
tags = [row[0] for row in cursor.fetchall()]
print(f"Tags: {tags}")

# Get linked memories
cursor.execute("""
    SELECT to_memory_id, link_type
    FROM memory_links
    WHERE from_memory_id = ?
""", (memory_id,))
links = cursor.fetchall()
print(f"Links: {links}")

conn.close()
```

---

## Understanding What's Recorded

### 1. During Conversations (`dmn chat`)
**Recorded in**:
- `memories` table: User message + Assistant response
- `memory_tags` table: Tags like "user_message", "assistant_response", "conversation"
- `sessions` table: Session metadata
- `agent_state` table: Updated conversation count
- `audit.log`: All operations timestamped

**Example**:
```
User: "What is 2+2?"
→ Creates working memory: mem_b21b023cb608
→ Tags: user_message
→ Session: sess_6a0a120f081e