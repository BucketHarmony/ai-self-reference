"""Context service - Assembles context for LLM API calls."""

from typing import List, Optional, Tuple

from ...domain.entities.memory import Memory
from ...domain.entities.state import AgentState
from ...domain.value_objects.memory_access_info import MemoryAccessInfo
from ...domain.repositories.memory_repository import MemoryRepository
from ...domain.repositories.state_repository import StateRepository
from ...domain.repositories.session_repository import SessionRepository
from ..ports.llm_client import LLMClient


class ContextService:
    """
    Application service for building LLM context.

    Assembles relevant memories, state, and session info into
    context strings for LLM API calls.
    """

    def __init__(
        self,
        memory_repo: MemoryRepository,
        state_repo: StateRepository,
        session_repo: SessionRepository,
        llm_client: LLMClient
    ):
        """
        Initialize context service.

        Args:
            memory_repo: Memory repository
            state_repo: State repository
            session_repo: Session repository
            llm_client: LLM client for token counting
        """
        self.memory_repo = memory_repo
        self.state_repo = state_repo
        self.session_repo = session_repo
        self.llm_client = llm_client

    def build_conversation_context(
        self,
        session_id: str,
        max_tokens: int = 50000,
        max_working_memories: int = 20,
        max_short_term_memories: int = 10,
        max_long_term_memories: int = 5
    ) -> Tuple[str, MemoryAccessInfo]:
        """
        Build context for a conversation turn.

        Includes:
        - Recent working memories (conversation history)
        - Relevant short-term memories (session context)
        - Important long-term memories (background knowledge)
        - Current agent state

        Args:
            session_id: Current session ID
            max_tokens: Maximum context size in tokens
            max_working_memories: Max working memories to include
            max_short_term_memories: Max short-term memories to include
            max_long_term_memories: Max long-term memories to include

        Returns:
            Tuple of (assembled context string, memory access info)
        """
        context_parts = []

        # Get agent state
        state = self.state_repo.load()
        context_parts.append(self._format_state(state))

        # Get session memories (working memories for this conversation)
        session_memories = self.memory_repo.find_by_session(session_id)
        working_memories = [m for m in session_memories if m.is_working_memory()]
        working_memories = working_memories[-max_working_memories:]  # Most recent

        if working_memories:
            context_parts.append(self._format_working_memories(working_memories))

        # Get recent short-term memories
        short_term = self.memory_repo.get_recent(max_short_term_memories, "short_term")
        if short_term:
            context_parts.append(self._format_short_term_memories(short_term))

        # Get important long-term memories
        long_term = self.memory_repo.get_recent(max_long_term_memories, "long_term")
        if long_term:
            context_parts.append(self._format_long_term_memories(long_term))

        # Assemble context
        full_context = "\n\n---\n\n".join(context_parts)

        # Check token count and truncate if needed
        token_count = self.llm_client.count_tokens(full_context)
        if token_count > max_tokens:
            # Truncate by removing older working memories
            # (More sophisticated compression could be implemented)
            full_context = self._truncate_context(context_parts, max_tokens)

        # Build memory access info
        latest_meso = short_term[0].content[:200] + "..." if short_term else ""
        latest_macro = long_term[0].content[:200] + "..." if long_term else ""

        access_info = MemoryAccessInfo(
            working_count=len(working_memories),
            short_term_count=len(short_term),
            long_term_count=len(long_term),
            latest_meso_summary=latest_meso,
            latest_macro_insight=latest_macro,
            working_memories=working_memories,
            short_term_memories=short_term,
            long_term_memories=long_term
        )

        return full_context, access_info

    def build_meso_loop_context(self, hours_back: int = 1) -> str:
        """
        Build context for meso-loop reflection.

        Includes working memories from the last N hours.

        Args:
            hours_back: How many hours of memories to include

        Returns:
            Context string for meso-loop
        """
        from datetime import datetime, timedelta

        end = datetime.now()
        start = end - timedelta(hours=hours_back)

        working_memories = self.memory_repo.find_by_timeframe(
            start, end, memory_type="working"
        )

        if not working_memories:
            return "No recent working memories to reflect on."

        context = "# Recent Working Memories (Last Hour)\n\n"
        for i, memory in enumerate(working_memories, 1):
            context += f"{i}. [{memory.created_at.strftime('%H:%M')}] {memory.content}\n"

        return context

    def build_macro_loop_context(self, days_back: int = 1) -> str:
        """
        Build context for macro-loop reflection.

        Includes short-term memories from the last N days plus
        recent long-term memories for context.

        Args:
            days_back: How many days of memories to include

        Returns:
            Context string for macro-loop
        """
        from datetime import datetime, timedelta

        end = datetime.now()
        start = end - timedelta(days=days_back)

        short_term_memories = self.memory_repo.find_by_timeframe(
            start, end, memory_type="short_term"
        )

        long_term_memories = self.memory_repo.get_recent(10, "long_term")

        context = "# Short-Term Memories (Recent Summaries)\n\n"
        for i, memory in enumerate(short_term_memories, 1):
            context += f"{i}. [{memory.created_at.strftime('%Y-%m-%d')}] {memory.content}\n\n"

        if long_term_memories:
            context += "\n\n# Long-Term Context (Background Knowledge)\n\n"
            for i, memory in enumerate(long_term_memories, 1):
                context += f"{i}. {memory.content}\n\n"

        return context

    def _format_state(self, state: AgentState) -> str:
        """Format agent state for context."""
        return f"""# Current State

Emotional State:
- Energy: {state.emotional_state.energy:.2f} (0=exhausted, 1=energized)
- Valence: {state.emotional_state.valence:.2f} (0=negative, 1=positive)
- Focus: {state.emotional_state.focus:.2f} (0=diffuse, 1=concentrated)

Stats:
- Total Conversations: {state.conversation_count}
- Total Memories: {state.total_memories}
- Meso-Loops: {state.meso_loop_count}
- Macro-Loops: {state.macro_loop_count}
"""

    def _format_working_memories(self, memories: List[Memory]) -> str:
        """Format working memories for context."""
        context = "# Recent Conversation (Working Memory)\n\n"
        for memory in memories:
            timestamp = memory.created_at.strftime('%H:%M')
            context += f"[{timestamp}] {memory.content}\n\n"
        return context

    def _format_short_term_memories(self, memories: List[Memory]) -> str:
        """Format short-term memories for context."""
        context = "# Recent Summaries (Short-Term Memory)\n\n"
        for i, memory in enumerate(memories, 1):
            date = memory.created_at.strftime('%Y-%m-%d')
            context += f"{i}. [{date}] {memory.summary or memory.content}\n"
        return context

    def _format_long_term_memories(self, memories: List[Memory]) -> str:
        """Format long-term memories for context."""
        context = "# Background Knowledge (Long-Term Memory)\n\n"
        for i, memory in enumerate(memories, 1):
            context += f"{i}. {memory.summary or memory.content}\n"
        return context

    def _truncate_context(self, context_parts: List[str], max_tokens: int) -> str:
        """
        Truncate context to fit within token limit.

        Simple strategy: remove from the middle of working memories first.
        """
        # For now, just join and truncate naively
        # A better implementation would intelligently remove less important parts
        full_context = "\n\n---\n\n".join(context_parts)

        # Estimate tokens and truncate if needed
        while self.llm_client.count_tokens(full_context) > max_tokens:
            # Remove 10% from the end
            truncate_at = int(len(full_context) * 0.9)
            full_context = full_context[:truncate_at] + "\n\n[... context truncated ...]"

        return full_context
