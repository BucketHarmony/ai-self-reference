"""Memory service - Application layer business logic for memory operations."""

from datetime import datetime, timedelta
from typing import List, Optional

from ...domain.entities.memory import Memory
from ...domain.repositories.memory_repository import MemoryRepository
from ..ports.llm_client import LLMClient
from ..ports.logger import Logger


class MemoryService:
    """
    Application service for memory operations.

    Orchestrates memory creation, retrieval, compression, and management.
    """

    def __init__(
        self,
        memory_repo: MemoryRepository,
        llm_client: LLMClient,
        logger: Logger
    ):
        """
        Initialize memory service.

        Args:
            memory_repo: Memory repository for persistence
            llm_client: LLM client for compression/summarization
            logger: Logger for audit trail
        """
        self.memory_repo = memory_repo
        self.llm_client = llm_client
        self.logger = logger

    def create_working_memory(
        self,
        content: str,
        source: str = "conversation",
        session_id: Optional[str] = None,
        tags: Optional[List[str]] = None,
        importance: int = 5
    ) -> Memory:
        """
        Create a new working memory.

        Args:
            content: Memory content
            source: Source of memory (conversation, meso_loop, macro_loop)
            session_id: Optional session ID
            tags: Optional list of tags
            importance: Importance score (0-10)

        Returns:
            Created memory
        """
        memory = Memory(
            content=content,
            memory_type="working",
            source=source,
            session_id=session_id,
            tags=tags or [],
            importance=importance
        )

        saved_memory = self.memory_repo.save(memory)

        self.logger.audit("memory_created", {
            "memory_id": saved_memory.id,
            "memory_type": "working",
            "source": source,
            "session_id": session_id
        })

        return saved_memory

    def create_short_term_memory(
        self,
        content: str,
        source: str = "meso_loop",
        tags: Optional[List[str]] = None,
        importance: int = 6
    ) -> Memory:
        """Create a short-term memory (typically from meso-loop compression)."""
        memory = Memory(
            content=content,
            memory_type="short_term",
            source=source,
            tags=tags or [],
            importance=importance
        )

        saved_memory = self.memory_repo.save(memory)

        self.logger.audit("memory_created", {
            "memory_id": saved_memory.id,
            "memory_type": "short_term",
            "source": source
        })

        return saved_memory

    def create_long_term_memory(
        self,
        content: str,
        source: str = "macro_loop",
        tags: Optional[List[str]] = None,
        importance: int = 8
    ) -> Memory:
        """Create a long-term memory (typically from macro-loop compression)."""
        memory = Memory(
            content=content,
            memory_type="long_term",
            source=source,
            tags=tags or [],
            importance=importance
        )

        saved_memory = self.memory_repo.save(memory)

        self.logger.audit("memory_created", {
            "memory_id": saved_memory.id,
            "memory_type": "long_term",
            "source": source
        })

        return saved_memory

    def get_recent_working_memories(
        self,
        limit: int = 20,
        session_id: Optional[str] = None
    ) -> List[Memory]:
        """
        Get recent working memories.

        Args:
            limit: Maximum number of memories to return
            session_id: Optional filter by session

        Returns:
            List of recent working memories
        """
        if session_id:
            memories = self.memory_repo.find_by_session(session_id)
            return [m for m in memories if m.is_working_memory()][:limit]
        else:
            return self.memory_repo.get_recent(limit, memory_type="working")

    def get_memories_by_timeframe(
        self,
        hours_ago: int,
        memory_type: Optional[str] = None
    ) -> List[Memory]:
        """
        Get memories from the last N hours.

        Args:
            hours_ago: How many hours back to search
            memory_type: Optional filter by type

        Returns:
            List of memories in timeframe
        """
        end = datetime.now()
        start = end - timedelta(hours=hours_ago)

        return self.memory_repo.find_by_timeframe(start, end, memory_type)

    def compress_working_to_short_term(
        self,
        working_memories: List[Memory],
        compression_prompt: str
    ) -> Memory:
        """
        Compress working memories into a short-term summary.

        Args:
            working_memories: List of working memories to compress
            compression_prompt: LLM prompt for compression

        Returns:
            New short-term memory containing the summary
        """
        if not working_memories:
            raise ValueError("No working memories to compress")

        # Assemble memories into context for LLM
        context = "\n\n".join([
            f"[{i+1}] {m.content}" for i, m in enumerate(working_memories)
        ])

        # Ask LLM to compress
        try:
            response = self.llm_client.send_message(
                prompt=f"{compression_prompt}\n\nMemories to compress:\n{context}",
                max_tokens=1000
            )

            # Create short-term memory with summary
            short_term = self.create_short_term_memory(
                content=response.content,
                source="meso_loop",
                tags=["compression", "meso_loop"],
                importance=7
            )

            # Link compressed memories to summary
            for working_mem in working_memories:
                self.memory_repo.link_memories(
                    source_id=short_term.id,
                    target_id=working_mem.id,
                    link_type="summary_of"
                )

            self.logger.info(
                f"Compressed {len(working_memories)} working memories into short-term memory",
                short_term_id=short_term.id,
                tokens_used=response.input_tokens + response.output_tokens
            )

            return short_term

        except Exception as e:
            self.logger.error(f"Failed to compress memories: {str(e)}")
            raise

    def find_by_tag(self, tag: str) -> List[Memory]:
        """Find memories by tag."""
        return self.memory_repo.find_by_tag(tag)

    def find_by_session(self, session_id: str) -> List[Memory]:
        """Find all memories for a session."""
        return self.memory_repo.find_by_session(session_id)

    def update_memory(self, memory: Memory) -> Memory:
        """Update an existing memory."""
        updated = self.memory_repo.update(memory)

        self.logger.audit("memory_updated", {
            "memory_id": updated.id,
            "memory_type": updated.memory_type
        })

        return updated

    def delete_memory(self, memory_id: str) -> bool:
        """Delete a memory."""
        success = self.memory_repo.delete(memory_id)

        if success:
            self.logger.audit("memory_deleted", {
                "memory_id": memory_id
            })

        return success

    def get_memory_stats(self) -> dict:
        """Get statistics about memories."""
        return {
            "working": self.memory_repo.count_by_type("working"),
            "short_term": self.memory_repo.count_by_type("short_term"),
            "long_term": self.memory_repo.count_by_type("long_term"),
            "semantic": self.memory_repo.count_by_type("semantic"),
        }
