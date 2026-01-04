# How the DMN Memory System Works - Current State

## Summary of Answers to Your Questions

### 1. When is the Master Prompt Sent?
**Every conversation turn** - sent as system_prompt with every LLM call

### 2. Do Loops Get Recent Chat Logs?
- **Meso-loop**: Only working memories (conversations) from last hour
- **Macro-loop**: Short-term summaries from last day + long-term context
- **Neither gets direct chat logs** - meso gets working memories, macro gets summaries

### 3. Are Meso/Macro Results Included in New Conversations?
**YES!** Every conversation automatically includes:
- Last 10 short-term memories (meso-loop summaries)
- Last 5 long-term memories (macro-loop insights)

## What the LLM Sees During Conversation

Every message you send includes this full context:

1. **System Prompt** (Master Prompt) - defines AI personality
2. **Agent State** - emotional state, conversation stats
3. **Working Memories** - last 20 messages from current session
4. **Short-Term Memories** - last 10 meso-loop summaries
5. **Long-Term Memories** - last 5 macro-loop insights
6. **Your Current Message**

This means the AI has access to:
- Recent conversation history
- Hourly reflection summaries
- Daily insight patterns
- Its own emotional/cognitive state
