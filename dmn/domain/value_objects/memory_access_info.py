"""Memory access information value object."""

from dataclasses import dataclass, field
from typing import List
from ..entities.memory import Memory


@dataclass(frozen=True)
class MemoryAccessInfo:
    """
    Information about which memories were accessed for a conversation.

    This allows the UI to notify users when memories are being used.
    """

    working_count: int = 0
    short_term_count: int = 0
    long_term_count: int = 0

    latest_meso_summary: str = ""
    latest_macro_insight: str = ""

    working_memories: List[Memory] = field(default_factory=list)
    short_term_memories: List[Memory] = field(default_factory=list)
    long_term_memories: List[Memory] = field(default_factory=list)

    def has_memories(self) -> bool:
        """Check if any memories were accessed."""
        return (self.working_count + self.short_term_count +
                self.long_term_count) > 0

    def summary_text(self) -> str:
        """Get a summary of memory access for display."""
        parts = []
        if self.working_count > 0:
            parts.append(f"{self.working_count} conversation")
        if self.short_term_count > 0:
            parts.append(f"{self.short_term_count} summary")
        if self.long_term_count > 0:
            parts.append(f"{self.long_term_count} insight")

        if not parts:
            return "No memories accessed"

        return f"Accessing: {', '.join(parts)}"
