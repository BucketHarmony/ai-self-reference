"""AgentState entity - Represents the persistent state of the DMN agent."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

from ..value_objects.emotional_state import EmotionalState


@dataclass
class AgentState:
    """
    AgentState entity representing the persistent state of the DMN agent.

    This is a singleton entity - only one instance exists in the system.
    """

    id: int = 1  # Always 1 (singleton)
    emotional_state: EmotionalState = field(default_factory=EmotionalState)
    last_meso_loop: Optional[datetime] = None
    last_macro_loop: Optional[datetime] = None
    meso_loop_count: int = 0
    macro_loop_count: int = 0
    conversation_count: int = 0
    total_memories: int = 0
    updated_at: datetime = field(default_factory=datetime.now)

    def __post_init__(self):
        """Validate state after initialization."""
        if self.id != 1:
            raise ValueError("AgentState id must always be 1 (singleton)")
        self._validate_counts()

    def _validate_counts(self):
        """Ensure all counts are non-negative."""
        if self.meso_loop_count < 0:
            raise ValueError("meso_loop_count cannot be negative")
        if self.macro_loop_count < 0:
            raise ValueError("macro_loop_count cannot be negative")
        if self.conversation_count < 0:
            raise ValueError("conversation_count cannot be negative")
        if self.total_memories < 0:
            raise ValueError("total_memories cannot be negative")

    def update_emotional_state(self, new_state: EmotionalState) -> None:
        """Update the emotional state."""
        self.emotional_state = new_state
        self.updated_at = datetime.now()

    def apply_emotional_delta(
        self,
        delta_energy: float = 0.0,
        delta_valence: float = 0.0,
        delta_focus: float = 0.0
    ) -> None:
        """Apply deltas to emotional state."""
        self.emotional_state = self.emotional_state.apply_delta(
            delta_energy=delta_energy,
            delta_valence=delta_valence,
            delta_focus=delta_focus
        )
        self.updated_at = datetime.now()

    def record_meso_loop(self, executed_at: Optional[datetime] = None) -> None:
        """Record a meso-loop execution."""
        self.last_meso_loop = executed_at or datetime.now()
        self.meso_loop_count += 1
        self.updated_at = datetime.now()

    def record_macro_loop(self, executed_at: Optional[datetime] = None) -> None:
        """Record a macro-loop execution."""
        self.last_macro_loop = executed_at or datetime.now()
        self.macro_loop_count += 1
        self.updated_at = datetime.now()

    def increment_conversation_count(self) -> None:
        """Increment the conversation counter."""
        self.conversation_count += 1
        self.updated_at = datetime.now()

    def increment_memory_count(self, count: int = 1) -> None:
        """Increment the total memory counter."""
        if count < 0:
            raise ValueError("count must be non-negative")
        self.total_memories += count
        self.updated_at = datetime.now()

    def should_run_meso_loop(self, interval_seconds: int) -> bool:
        """
        Determine if meso-loop should run based on configured interval.

        Args:
            interval_seconds: Minimum seconds between meso-loops

        Returns:
            True if enough time has elapsed since last meso-loop
        """
        if self.last_meso_loop is None:
            return True

        elapsed = (datetime.now() - self.last_meso_loop).total_seconds()
        return elapsed >= interval_seconds

    def should_run_macro_loop(self, interval_seconds: int) -> bool:
        """
        Determine if macro-loop should run based on configured interval.

        Args:
            interval_seconds: Minimum seconds between macro-loops

        Returns:
            True if enough time has elapsed since last macro-loop
        """
        if self.last_macro_loop is None:
            return True

        elapsed = (datetime.now() - self.last_macro_loop).total_seconds()
        return elapsed >= interval_seconds

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"AgentState(conversations={self.conversation_count}, "
            f"memories={self.total_memories}, "
            f"meso_loops={self.meso_loop_count}, "
            f"macro_loops={self.macro_loop_count}, "
            f"emotional={self.emotional_state})"
        )
