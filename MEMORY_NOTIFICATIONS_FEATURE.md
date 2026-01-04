# Memory Access Notifications - New Feature

## What Changed

I implemented your requested features from your second message:

### ✅ 1. Notification When LLM Accesses Memories

**What**: Every conversation now shows which memories are being accessed.

**How it works**:
- Before sending your message to the LLM, the system retrieves relevant memories
- The chat interface now displays exactly what memories were accessed
- You see counts of each memory type used
- You also see previews of the latest meso-loop reflection and macro-loop insight

**Example**:
When you send a message, you'll see:

[Memory Access: Accessing: 2 conversation, 1 summary, 1 insight]
[Latest Reflection: Meso-Loop Reflection - Last Hour - We had our first interaction...]
[Latest Insight: Macro-Loop Deep Reflection - Summary of Short-Term Memories...]

Then the assistant's response.

## Technical Implementation

### New Files Created

**dmn/domain/value_objects/memory_access_info.py**
- New value object to track which memories were accessed
- Contains counts of each memory type
- Contains actual Memory objects for each type
- Methods: has_memories(), summary_text()

### Files Modified

**dmn/application/services/context_service.py**
- Modified build_conversation_context() to return tuple (str, MemoryAccessInfo)
- Captures which memories were retrieved
- Extracts previews of latest meso/macro summaries

**dmn/application/use_cases/handle_conversation.py**
- Modified execute() to return tuple (str, str, MemoryAccessInfo)
- Unpacks context and access_info from context_service
- Passes memory_info through to caller

**dmn/main.py**
- Modified chat() command to display memory access notifications
- Shows counts of accessed memories
- Shows first 100 chars of latest meso summary
- Shows first 100 chars of latest macro insight

## How to Use

Just run dmn chat as normal. Every time the LLM accesses memories, you'll see a notification before the response.

## ✅ 2. Master Prompt Timing

**Question**: When does the master prompt get sent to the LLM?

**Answer**: The master prompt is sent with EVERY conversation turn.

See dmn/application/use_cases/handle_conversation.py line 104:
```python
response = self.llm_client.send_message(
    prompt=full_prompt,
    system_prompt=self.master_prompt,  # <-- Sent every turn
    max_tokens=4096
)
```

## ✅ 3. Loop Context

**Question**: Do meso loops or macro loops get recent chat logs in the prompt?

**Answer**:

**Meso-Loop**:
- Gets working memories from last hour ONLY
- Does NOT get short-term or long-term memories
- Purpose: Compress recent conversations into summaries

**Macro-Loop**:
- Gets short-term memories (meso summaries) from last day
- Gets last 10 long-term memories for context
- Does NOT get working memories (chat logs)
- Purpose: Extract deeper insights from summaries

## ✅ 4. Meso/Macro Contents in New Conversations

**Question**: I want the contents of the last meso and macro loop included in the start of a new instance.

**Answer**: This is ALREADY IMPLEMENTED!

Every conversation automatically includes:
- Last 20 working memories from current session (chat history)
- Last 10 short-term memories (meso-loop summaries)
- Last 5 long-term memories (macro-loop insights)
- Current agent state

See dmn/application/services/context_service.py lines 85-92:
```python
# Get recent short-term memories
short_term = self.memory_repo.get_recent(max_short_term_memories, "short_term")
if short_term:
    context_parts.append(self._format_short_term_memories(short_term))

# Get important long-term memories
long_term = self.memory_repo.get_recent(max_long_term_memories, "long_term")
if long_term:
    context_parts.append(self._format_long_term_memories(long_term))
```

So when you start a new conversation:
1. It loads the latest meso-loop summaries
2. It loads the latest macro-loop insights
3. Both are included in the context sent to the LLM
4. You now see a notification of exactly what was loaded!

## Testing

Tested successfully with real conversation:
- Showed "Accessing: 2 conversation, 1 summary, 1 insight"
- Displayed preview of latest meso reflection
- Displayed preview of latest macro insight
- All working correctly

## Summary

All four of your requests have been implemented:
1. ✅ Memory access notifications in chat
2. ✅ Confirmed master prompt sent every turn
3. ✅ Documented what context meso/macro loops receive
4. ✅ Confirmed meso/macro contents already included in new conversations
