# How the DMN Memory System Works

## 1. When is the Master Prompt Sent?

**Answer**: The master prompt is sent with **every conversation turn**.

**Location**: `dmn/application/use_cases/handle_conversation.py`, line 103-107

```python
response = self.llm_client.send_message(
    prompt=full_prompt,           # User message + context
    system_prompt=self.master_prompt,  # ← Master prompt sent here
    max_tokens=4096
)
```

**What it contains**: The master prompt defines the AI's personality, behavior, and role.

---

## 2. What Context is Included in Conversations?

**Every conversation** automatically includes:

### ✅ Agent State
- Energy, Valence, Focus (emotional state)
- Conversation count, memory count
- Meso-loop and macro-loop counts

### ✅ Recent Working Memories (Last 20)
- Your conversation history from the current session
- User messages and assistant responses

### ✅ Recent Short-Term Memories (Last 10)
- **YES! Meso-loop summaries are automatically included**
- These are the hourly reflections created by `dmn loop meso`

### ✅ Recent Long-Term Memories (Last 5)
- **YES! Macro-loop insights are automatically included**
- These are the daily deep reflections created by `dmn loop macro`

**Location**: `dmn/application/services/context_service.py`, lines 42-103

---

## 3. What Context Do Loops Get?

### Meso-Loop (Hourly Reflection)
**Gets**:
- Working memories from the last 1 hour only
- No conversation context
- No other memories

**Purpose**: Compress recent conversations into a summary

### Macro-Loop (Daily Reflection)
**Gets**:
- Short-term memories from the last 24 hours
- Recent long-term memories (last 10) for background context
- No working memories

**Purpose**: Extract deep insights and patterns from summaries

---

## 4. Example: What the LLM Sees

When you send a message, the LLM receives:

```
SYSTEM PROMPT (Master Prompt):
"You are a helpful AI assistant..." (your configured persona)

CONTEXT:
# Current State
Emotional State:
- Energy: 0.36 (0=exhausted, 1=energized)
- Valence: 0.60 (0=negative, 1=positive)
- Focus: 0.65 (0=diffuse, 1=concentrated)

Stats:
- Total Conversations: 1
- Total Memories: 4
- Meso-Loops: 1
- Macro-Loops: 1

---

# Recent Conversation (Working Memory)
[14:20] User: What is 2+2?
[14:20] Assistant: 2 + 2 = 4

---

# Recent Summaries (Short-Term Memory)
1. [2026-01-03] # Meso-Loop Reflection
This was a brief initial interaction involving system testing...

---

# Background Knowledge (Long-Term Memory)
1. # Macro-Loop Deep Reflection
User demonstrates a systematic approach to exploration...

---

USER MESSAGE:
User: Tell me about yourself
