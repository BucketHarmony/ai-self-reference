# DMN System - Complete User Guide

## Table of Contents
1. [Getting Started](#getting-started)
2. [Interactive Chat](#interactive-chat)
3. [Viewing Memories](#viewing-memories)
4. [Understanding Memory Types](#understanding-memory-types)
5. [Running Reflection Loops](#running-reflection-loops)
6. [Viewing Logs and Recordings](#viewing-logs-and-recordings)
7. [System State and Statistics](#system-state-and-statistics)
8. [Advanced Usage](#advanced-usage)
9. [File Structure](#file-structure)

---

## Getting Started

### Initial Setup

1. **Set your API key** (required):
```bash
# Windows (PowerShell)
$env:ANTHROPIC_API_KEY="sk-ant-your-key-here"

# Windows (Command Prompt)
set ANTHROPIC_API_KEY=sk-ant-your-key-here

# Linux/Mac
export ANTHROPIC_API_KEY=sk-ant-your-key-here
```

Or add to `.env` file in the project root:
```
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

2. **Initialize the system** (first time only):
```bash
dmn init
```

Expected output:
```
Initializing DMN system...
[OK] Database initialized
[OK] Agent state initialized
[OK] Database location: data/memories.db

DMN system ready!
```

---

## Interactive Chat

### Starting a New Conversation

```bash
dmn chat --new
```

What happens:
- Creates a new session with unique ID (e.g., `sess_6a0a120f081e`)
- Stores all messages as working memories
- Updates emotional state based on interaction
- Maintains full conversation context

### Resuming a Previous Session

```bash
dmn chat --session sess_6a0a120f081e
```

Replace `sess_6a0a120f081e` with your actual session ID.

### Example Chat Session

```
DMN Chat - Interactive Mode
Session: sess_new_123456
Type 'exit' or 'quit' to end

You: Hello! How are you today?
Assistant: I'm doing well, thank you for asking! How can I help you today?

You: What's the capital of France?
Assistant: The capital of France is Paris.

You: Tell me more about it
Assistant: Paris is the capital and largest city of France, located on the Seine River...

You: exit
Goodbye!
```

**What gets recorded:**
- Each user message → Working memory (tagged: `user_message`, `conversation`)
- Each assistant response → Working memory (tagged: `assistant_response`, `conversation`)
- Conversation metadata → Session record
- Emotional state changes → Agent state

---

## Viewing Memories

### 1. List All Recent Memories

```bash
dmn memory list
```

**Output:**
```
Recent Memories (4)
============================================================

[mem_25f666356a4d] WORKING
Created: 2026-01-03 14:19:46
Importance: 7/10
Tags: initialization, test

User: Hello, testing the DMN system!

[mem_abc123def456] WORKING
Created: 2026-01-03 14:20:02
Importance: 5/10
Tags: conversation, user_message

User: What is 2+2?

[mem_xyz789ghi012] WORKING
Created: 2026-01-03 14:20:05
Importance: 5/10
Tags: conversation, assistant_response