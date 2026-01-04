# DMN Quick Start Guide

## 🚀 Basic Usage

### 1. Have a Conversation
```bash
dmn chat --new
```
Type your messages, get responses. Type `exit` to quit.

### 2. View Your Memories
```bash
# See all recent memories
dmn memory list

# See only conversations
dmn memory list --type working

# See summaries (created by meso-loop)
dmn memory list --type short_term

# See insights (created by macro-loop)
dmn memory list --type long_term
```

### 3. View Statistics
```bash
dmn memory stats
```
Shows:
- Count of each memory type
- Total conversations
- Emotional state (Energy, Valence, Focus)

### 4. Run Reflection Loops

**Meso-Loop (Hourly Summary)**
```bash
dmn loop meso
```
- Compresses recent conversations into a summary
- Creates short-term memories

**Macro-Loop (Daily Insights)**
```bash
dmn loop macro
```
- Analyzes short-term memories for patterns
- Creates long-term insights

**Check Loop Status**
```bash
dmn loop status
```

## 📂 Where Everything Is Stored

### Database
- **Location**: `data/memories.db`
- **Type**: SQLite database
- **Contains**: All memories, sessions, agent state

### Logs
- **Location**: `data/logs/`
- **Files**:
  - `app.log` - General activity
  - `api.log` - API calls to Claude
  - `audit.log` - Memory operations
  - `error.log` - Errors

### View Logs
```bash
# Windows
type data\logs\app.log
type data\logs\audit.log

# Linux/Mac
cat data/logs/app.log
tail -f data/logs/app.log  # Follow in real-time
```

## 🔍 Understanding Memory Types

```
WORKING MEMORY (Raw conversations)
    ↓ Meso-Loop (hourly)
SHORT-TERM MEMORY (Summaries)
    ↓ Macro-Loop (daily)
LONG-TERM MEMORY (Insights)
    ↓
SEMANTIC MEMORY (Knowledge)
```

### Example Flow

1. **You chat**: "What's 2+2?"
   - Creates WORKING memory: "User: What's 2+2?"
   - Creates WORKING memory: "Assistant: 2 + 2 = 4"

2. **Run meso-loop**: `dmn loop meso`
   - Reads all working memories from last hour
   - Creates SHORT-TERM memory: "User asked basic math question..."

3. **Run macro-loop**: `dmn loop macro`
   - Reads all short-term memories from last 24 hours
   - Creates LONG-TERM memory: "User demonstrates exploratory behavior..."

## 🔎 Viewing Specific Memories

### By Type
```bash
dmn memory list --type working      # Conversations
dmn memory list --type short_term   # Hourly summaries
dmn memory list --type long_term    # Daily insights
```

### By Count
```bash
dmn memory list --limit 10  # Show only 10 most recent
```

### Search by Tag
```bash
dmn memory search query --tag conversation
dmn memory search query --tag reflection
```

## 📊 What Gets Recorded

### During Conversations (`dmn chat`)
- Every message you send → Working memory
- Every response you get → Working memory
- Session metadata (ID, timestamp, message count)
- State updates (conversation count, emotional state)

### During Meso-Loop (`dmn loop meso`)
- Short-term summary of recent conversations
- Links from working memories to summary
- State update (meso-loop count, timestamp)
- Log entry in `audit.log`

### During Macro-Loop (`dmn loop macro`)
- Long-term insight from short-term summaries
- Links from short-term to long-term
- State update (macro-loop count, emotional adjustments)
- Log entry in `audit.log`

## 📖 Example Session

```bash
# 1. Start chatting
$ dmn chat --new
You: Hello! Can you help me understand DMN?
Assistant: Of course! DMN is a self-reflective AI system...
You: exit

# 2. Check what was created
$ dmn memory stats
Working memories: 2
Short-term memories: 0
Long-term memories: 0
Conversations: 1

# 3. View the conversation memories
$ dmn memory list --type working
[mem_abc123] WORKING
User: Hello! Can you help me understand DMN?

[mem_def456] WORKING
Assistant: Of course! DMN is a self-reflective AI system...

# 4. Run meso-loop to create summary
$ dmn loop meso
Meso-loop completed successfully!
Memories processed: 2
Memories created: 1 (short-term)

# 5. View the summary
$ dmn memory list --type short_term
[mem_ghi789] SHORT_TERM
# Meso-Loop Reflection
User asked about DMN system and received explanation...

# 6. Check updated stats
$ dmn memory stats
Working memories: 2
Short-term memories: 1
Long-term memories: 0

# 7. Run macro-loop (after having more summaries)
$ dmn loop macro
Macro-loop completed successfully!
Memories processed: 1
Memories created: 1 (long-term)

# 8. View the insight
$ dmn memory list --type long_term
[mem_jkl012] LONG_TERM
# Deep Reflection
User demonstrates curiosity about system architecture...
```

## 🗄️ Direct Database Access

If you want to explore the raw data:

```bash
sqlite3 data/memories.db

# View all tables
.tables

# See all memories
SELECT id, memory_type, content FROM memories LIMIT 10;

# Count by type
SELECT memory_type, COUNT(*) FROM memories GROUP BY memory_type;

# Exit
.quit
```

## 🔧 Common Tasks

### Export All Memories
```python
import sqlite3
import json

conn = sqlite3.connect('data/memories.db')
cursor = conn.cursor()
cursor.execute("SELECT * FROM memories")

memories = [dict(zip([col[0] for col in cursor.description], row))
            for row in cursor.fetchall()]

with open('export.json', 'w') as f:
    json.dump(memories, f, indent=2, default=str)
```

### Backup Database
```bash
# Windows
copy data\memories.db backups\memories_backup.db

# Linux/Mac
cp data/memories.db backups/memories_$(date +%Y%m%d).db
```

### View Recent Activity
```bash
# Last 20 log entries
tail -20 data/logs/app.log

# Watch logs in real-time
tail -f data/logs/app.log
```

## 🎯 Typical Workflow

1. **Morning**: Run `dmn loop macro` to get daily insights
2. **Throughout day**: Have conversations with `dmn chat --new`
3. **Every hour**: Run `dmn loop meso` to create summaries
4. **Review**: Check `dmn memory stats` and `dmn memory list --type long_term`

## ❓ Troubleshooting

**Problem**: No memories found
**Solution**: Have a conversation first: `dmn chat --new`

**Problem**: Meso-loop returns "No working memories"
**Solution**: The memories might be older than 1 hour, or already processed

**Problem**: Connection errors
**Solution**: Check API key is set: `echo $ANTHROPIC_API_KEY`

**Problem**: Want to see what happened
**Solution**: Check logs: `cat data/logs/error.log`

## 📚 File Locations Summary

```
E:\code\dmn\
├── data\
│   ├── memories.db          ← All your data
│   └── logs\
│       ├── app.log          ← What happened
│       ├── api.log          ← API calls
│       ├── audit.log        ← Memory operations
│       └── error.log        ← Errors
│
├── config\
│   └── default.yaml         ← Settings
│
├── .env                     ← Your API key
└── QUICK_START.md           ← This file
```

---

**That's it!** Start with `dmn chat --new` and explore from there.

For detailed documentation, see `docs/USER_GUIDE.md` (coming soon).
