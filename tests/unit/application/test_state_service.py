"""Unit tests for StateService."""

import pytest
from unittest.mock import Mock
from datetime import datetime

from dmn.application.services.state_service import StateService
from dmn.domain.entities.state import AgentState
from dmn.domain.value_objects.emotional_state import EmotionalState


class TestStateService:
    """Test StateService application logic."""

    @pytest.fixture
    def mock_state_repo(self):
        """Create mock state repository."""
        return Mock()

    @pytest.fixture
    def mock_logger(self):
        """Create mock logger."""
        return Mock()

    @pytest.fixture
    def state_service(self, mock_state_repo, mock_logger):
        """Create StateService with mocked dependencies."""
        return StateService(
            state_repo=mock_state_repo,
            logger=mock_logger
        )

    @pytest.fixture
    def sample_state(self):
        """Create a sample agent state."""
        return AgentState(
            emotional_state=EmotionalState(energy=0.6, valence=0.7, focus=0.5),
            conversation_count=10,
            total_memories=50,
            meso_loop_count=5,
            macro_loop_count=2
        )

    def test_get_current_state(self, state_service, mock_state_repo, sample_state):
        """Test getting current state."""
        mock_state_repo.load.return_value = sample_state

        state = state_service.get_current_state()

        assert state.conversation_count == 10
        assert state.total_memories == 50
        mock_state_repo.load.assert_called_once()

    def test_update_after_conversation(self, state_service, mock_state_repo, sample_state):
        """Test updating state after a conversation."""
        mock_state_repo.save.return_value = sample_state

        updated_state = state_service.update_after_conversation(sample_state)

        # Verify conversation count was incremented
        assert sample_state.conversation_count == 11  # Was 10, now 11

        # Verify energy increased slightly (engagement)
        assert sample_state.emotional_state.energy > 0.6

        # Verify state was saved
        mock_state_repo.save.assert_called_once_with(sample_state)

        # Verify audit log
        mock_logger = state_service.logger
        mock_logger.audit.assert_called_once()

    def test_update_after_meso_loop(self, state_service, mock_state_repo, sample_state):
        """Test updating state after meso-loop execution."""
        mock_state_repo.save.return_value = sample_state

        emotional_delta = {
            'energy': -0.05,
            'valence': 0.02,
            'focus': 0.05
        }

        updated_state = state_service.update_after_meso_loop(
            sample_state,
            emotional_delta=emotional_delta
        )

        # Verify meso-loop count incremented
        assert sample_state.meso_loop_count == 6  # Was 5

        # Verify last_meso_loop timestamp set
        assert sample_state.last_meso_loop is not None
        assert isinstance(sample_state.last_meso_loop, datetime)

        # Verify emotional state updated
        # Energy should have decreased by 0.05 from 0.6
        assert abs(sample_state.emotional_state.energy - 0.55) < 0.01

        # Verify saved
        mock_state_repo.save.assert_called_once()

    def test_update_after_meso_loop_no_emotional_delta(
        self, state_service, mock_state_repo, sample_state
    ):
        """Test meso-loop update without emotional changes."""
        original_energy = sample_state.emotional_state.energy
        mock_state_repo.save.return_value = sample_state

        state_service.update_after_meso_loop(sample_state, emotional_delta=None)

        # Emotional state should be unchanged
        assert sample_state.emotional_state.energy == original_energy

        # But loop count should increment
        assert sample_state.meso_loop_count == 6

    def test_update_after_macro_loop(self, state_service, mock_state_repo, sample_state):
        """Test updating state after macro-loop execution."""
        mock_state_repo.save.return_value = sample_state

        emotional_delta = {
            'energy': -0.1,
            'valence': 0.1,
            'focus': 0.1
        }

        state_service.update_after_macro_loop(
            sample_state,
            emotional_delta=emotional_delta
        )

        # Verify macro-loop count incremented
        assert sample_state.macro_loop_count == 3  # Was 2

        # Verify last_macro_loop timestamp set
        assert sample_state.last_macro_loop is not None

        # Verify emotional state updated
        assert abs(sample_state.emotional_state.energy - 0.50) < 0.01  # 0.6 - 0.1
        assert abs(sample_state.emotional_state.valence - 0.80) < 0.01  # 0.7 + 0.1

        mock_state_repo.save.assert_called_once()

    def test_update_emotional_state(self, state_service, mock_state_repo, sample_state):
        """Test directly updating emotional state."""
        mock_state_repo.save.return_value = sample_state

        state_service.update_emotional_state(
            sample_state,
            energy=0.9,
            valence=0.8,
            focus=0.6
        )

        # Verify emotional state was updated
        assert sample_state.emotional_state.energy == 0.9
        assert sample_state.emotional_state.valence == 0.8
        assert sample_state.emotional_state.focus == 0.6

        mock_state_repo.save.assert_called_once()

    def test_update_emotional_state_partial(self, state_service, mock_state_repo, sample_state):
        """Test updating only some emotional state values."""
        original_focus = sample_state.emotional_state.focus
        mock_state_repo.save.return_value = sample_state

        state_service.update_emotional_state(
            sample_state,
            energy=0.8,  # Update energy
            valence=0.9  # Update valence
            # Don't update focus
        )

        assert sample_state.emotional_state.energy == 0.8
        assert sample_state.emotional_state.valence == 0.9
        assert sample_state.emotional_state.focus == original_focus  # Unchanged

    def test_increment_memory_count(self, state_service, mock_state_repo, sample_state):
        """Test incrementing memory count."""
        mock_state_repo.save.return_value = sample_state

        state_service.increment_memory_count(sample_state, count=3)

        assert sample_state.total_memories == 53  # Was 50, +3
        mock_state_repo.save.assert_called_once()

    def test_should_run_meso_loop_when_never_run(self, state_service, mock_state_repo):
        """Test should_run_meso_loop returns True when never run."""
        state = AgentState(last_meso_loop=None)
        mock_state_repo.load.return_value = state

        should_run = state_service.should_run_meso_loop(interval_seconds=3600)

        assert should_run is True

    def test_should_run_meso_loop_when_enough_time_passed(
        self, state_service, mock_state_repo
    ):
        """Test should_run_meso_loop returns True when interval elapsed."""
        # Last run was 2 hours ago
        last_run = datetime.now() - timedelta(hours=2)
        state = AgentState(last_meso_loop=last_run)
        mock_state_repo.load.return_value = state

        # Interval is 1 hour
        should_run = state_service.should_run_meso_loop(interval_seconds=3600)

        assert should_run is True

    def test_should_run_meso_loop_when_not_enough_time(
        self, state_service, mock_state_repo
    ):
        """Test should_run_meso_loop returns False when interval not elapsed."""
        # Last run was 30 minutes ago
        from datetime import timedelta
        last_run = datetime.now() - timedelta(minutes=30)
        state = AgentState(last_meso_loop=last_run)
        mock_state_repo.load.return_value = state

        # Interval is 1 hour
        should_run = state_service.should_run_meso_loop(interval_seconds=3600)

        assert should_run is False

    def test_should_run_macro_loop(self, state_service, mock_state_repo):
        """Test should_run_macro_loop logic."""
        # Never run
        state = AgentState(last_macro_loop=None)
        mock_state_repo.load.return_value = state

        should_run = state_service.should_run_macro_loop(interval_seconds=86400)
        assert should_run is True

        # Run 2 days ago (interval is 1 day)
        from datetime import timedelta
        last_run = datetime.now() - timedelta(days=2)
        state.last_macro_loop = last_run

        should_run = state_service.should_run_macro_loop(interval_seconds=86400)
        assert should_run is True

    def test_initialize_if_needed_when_exists(self, state_service, mock_state_repo, sample_state):
        """Test initialize_if_needed when state already exists."""
        mock_state_repo.exists.return_value = True
        mock_state_repo.load.return_value = sample_state

        state = state_service.initialize_if_needed()

        assert state == sample_state
        mock_state_repo.exists.assert_called_once()
        mock_state_repo.load.assert_called_once()
        mock_state_repo.initialize_default.assert_not_called()

    def test_initialize_if_needed_when_not_exists(self, state_service, mock_state_repo):
        """Test initialize_if_needed creates new state when doesn't exist."""
        mock_state_repo.exists.return_value = False
        new_state = AgentState()
        mock_state_repo.initialize_default.return_value = new_state

        state = state_service.initialize_if_needed()

        assert state == new_state
        mock_state_repo.initialize_default.assert_called_once()

    def test_audit_logging(self, state_service, mock_state_repo, mock_logger, sample_state):
        """Test that state updates are logged for audit."""
        mock_state_repo.save.return_value = sample_state

        state_service.update_after_meso_loop(sample_state)

        # Verify audit was called
        mock_logger.audit.assert_called_once()
        audit_call = mock_logger.audit.call_args
        assert audit_call[0][0] == "state_updated"
        # Extract details dict from either positional or keyword args
        details = audit_call[0][1] if len(audit_call[0]) > 1 else audit_call[1]
        assert details["reason"] == "meso_loop"
        assert "emotional_state" in details


from datetime import timedelta
