"""State service - Application layer business logic for state management."""

from datetime import datetime

from ...domain.entities.state import AgentState
from ...domain.value_objects.emotional_state import EmotionalState
from ...domain.repositories.state_repository import StateRepository
from ..ports.logger import Logger


class StateService:
    """
    Application service for agent state management.

    Handles state persistence, updates, and queries.
    """

    def __init__(self, state_repo: StateRepository, logger: Logger):
        """
        Initialize state service.

        Args:
            state_repo: State repository for persistence
            logger: Logger for audit trail
        """
        self.state_repo = state_repo
        self.logger = logger

    def get_current_state(self) -> AgentState:
        """
        Get current agent state.

        Returns:
            Current agent state (loads from DB or creates default)
        """
        return self.state_repo.load()

    def update_after_conversation(self, state: AgentState) -> AgentState:
        """
        Update state after a conversation turn.

        Increments conversation count and applies minor emotional adjustments.

        Args:
            state: Current state to update

        Returns:
            Updated state
        """
        state.increment_conversation_count()

        # Apply small emotional adjustments (engagement increases energy slightly)
        state.apply_emotional_delta(delta_energy=0.01)

        saved_state = self.state_repo.save(state)

        self.logger.audit("state_updated", {
            "reason": "conversation",
            "conversation_count": saved_state.conversation_count
        })

        return saved_state

    def update_after_meso_loop(
        self,
        state: AgentState,
        emotional_delta: dict = None
    ) -> AgentState:
        """
        Update state after meso-loop execution.

        Args:
            state: Current state
            emotional_delta: Optional emotional state changes

        Returns:
            Updated state
        """
        state.record_meso_loop()

        # Apply emotional updates if provided
        if emotional_delta:
            state.apply_emotional_delta(
                delta_energy=emotional_delta.get('energy', 0.0),
                delta_valence=emotional_delta.get('valence', 0.0),
                delta_focus=emotional_delta.get('focus', 0.0)
            )

        saved_state = self.state_repo.save(state)

        self.logger.audit("state_updated", {
            "reason": "meso_loop",
            "meso_loop_count": saved_state.meso_loop_count,
            "emotional_state": {
                "energy": saved_state.emotional_state.energy,
                "valence": saved_state.emotional_state.valence,
                "focus": saved_state.emotional_state.focus
            }
        })

        return saved_state

    def update_after_macro_loop(
        self,
        state: AgentState,
        emotional_delta: dict = None
    ) -> AgentState:
        """
        Update state after macro-loop execution.

        Args:
            state: Current state
            emotional_delta: Optional emotional state changes

        Returns:
            Updated state
        """
        state.record_macro_loop()

        # Apply emotional updates if provided
        if emotional_delta:
            state.apply_emotional_delta(
                delta_energy=emotional_delta.get('energy', 0.0),
                delta_valence=emotional_delta.get('valence', 0.0),
                delta_focus=emotional_delta.get('focus', 0.0)
            )

        saved_state = self.state_repo.save(state)

        self.logger.audit("state_updated", {
            "reason": "macro_loop",
            "macro_loop_count": saved_state.macro_loop_count,
            "emotional_state": {
                "energy": saved_state.emotional_state.energy,
                "valence": saved_state.emotional_state.valence,
                "focus": saved_state.emotional_state.focus
            }
        })

        return saved_state

    def update_emotional_state(
        self,
        state: AgentState,
        energy: float = None,
        valence: float = None,
        focus: float = None
    ) -> AgentState:
        """
        Directly update emotional state.

        Args:
            state: Current state
            energy: New energy value (0.0-1.0)
            valence: New valence value (0.0-1.0)
            focus: New focus value (0.0-1.0)

        Returns:
            Updated state
        """
        new_emotional_state = state.emotional_state.update(
            energy=energy,
            valence=valence,
            focus=focus
        )

        state.update_emotional_state(new_emotional_state)

        saved_state = self.state_repo.save(state)

        self.logger.audit("emotional_state_updated", {
            "energy": saved_state.emotional_state.energy,
            "valence": saved_state.emotional_state.valence,
            "focus": saved_state.emotional_state.focus
        })

        return saved_state

    def increment_memory_count(self, state: AgentState, count: int = 1) -> AgentState:
        """
        Increment total memory count.

        Args:
            state: Current state
            count: Number to increment by

        Returns:
            Updated state
        """
        state.increment_memory_count(count)
        return self.state_repo.save(state)

    def should_run_meso_loop(self, interval_seconds: int = 3600) -> bool:
        """
        Check if meso-loop should run based on interval.

        Args:
            interval_seconds: Minimum seconds between loops (default: 1 hour)

        Returns:
            True if loop should run
        """
        state = self.get_current_state()
        return state.should_run_meso_loop(interval_seconds)

    def should_run_macro_loop(self, interval_seconds: int = 86400) -> bool:
        """
        Check if macro-loop should run based on interval.

        Args:
            interval_seconds: Minimum seconds between loops (default: 24 hours)

        Returns:
            True if loop should run
        """
        state = self.get_current_state()
        return state.should_run_macro_loop(interval_seconds)

    def initialize_if_needed(self) -> AgentState:
        """
        Initialize state if it doesn't exist.

        Returns:
            Current or newly initialized state
        """
        if not self.state_repo.exists():
            self.logger.info("Initializing agent state for first time")
            return self.state_repo.initialize_default()
        return self.state_repo.load()
