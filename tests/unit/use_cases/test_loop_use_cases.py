"""Unit tests for Loop Use Cases (Meso and Macro)."""

import pytest
from unittest.mock import Mock
from datetime import datetime

from dmn.application.use_cases.run_meso_loop import RunMesoLoopUseCase
from dmn.application.use_cases.run_macro_loop import RunMacroLoopUseCase
from dmn.domain.entities.memory import Memory
from dmn.domain.entities.state import AgentState
from dmn.application.ports.llm_client import LLMResponse


class TestRunMesoLoopUseCase:
    """Test RunMesoLoopUseCase."""

    @pytest.fixture
    def mock_memory_service(self):
        """Create mock memory service."""
        return Mock()

    @pytest.fixture
    def mock_context_service(self):
        """Create mock context service."""
        mock = Mock()
        mock.build_meso_loop_context.return_value = "Working memories context"
        return mock

    @pytest.fixture
    def mock_state_service(self):
        """Create mock state service."""
        mock = Mock()
        mock.get_current_state.return_value = AgentState()
        return mock

    @pytest.fixture
    def mock_llm_client(self):
        """Create mock LLM client."""
        return Mock()

    @pytest.fixture
    def mock_logger(self):
        """Create mock logger."""
        return Mock()

    @pytest.fixture
    def use_case(
        self,
        mock_memory_service,
        mock_context_service,
        mock_state_service,
        mock_llm_client,
        mock_logger
    ):
        """Create RunMesoLoopUseCase with mocked dependencies."""
        return RunMesoLoopUseCase(
            memory_service=mock_memory_service,
            context_service=mock_context_service,
            state_service=mock_state_service,
            llm_client=mock_llm_client,
            logger=mock_logger,
            meso_loop_prompt="Reflect on recent memories:"
        )

    def test_execute_with_working_memories(
        self, use_case, mock_memory_service, mock_llm_client
    ):
        """Test meso-loop execution with working memories to process."""
        # Setup
        working_memories = [
            Memory(id="w1", content="User asked question", memory_type="working"),
            Memory(id="w2", content="I provided answer", memory_type="working"),
        ]
        mock_memory_service.get_memories_by_timeframe.return_value = working_memories

        # Mock LLM reflection
        mock_llm_client.send_message.return_value = LLMResponse(
            content="Summary: Helpful Q&A exchange about topic X",
            model="claude",
            input_tokens=200,
            output_tokens=50,
            stop_reason="end_turn"
        )

        # Mock created short-term memory
        short_term = Memory(
            id="st_123",
            content="Summary: Helpful Q&A exchange about topic X",
            memory_type="short_term"
        )
        mock_memory_service.create_short_term_memory.return_value = short_term

        # Execute
        result = use_case.execute()

        # Verify
        assert result.success is True
        assert result.loop_type == "meso"
        assert result.memories_processed == 2
        assert result.memories_created == 1
        assert result.tokens_used == 250  # 200 + 50

        # Verify short-term memory was created
        mock_memory_service.create_short_term_memory.assert_called_once()

    def test_execute_with_no_memories(self, use_case, mock_memory_service):
        """Test meso-loop when no working memories exist."""
        # Setup - no memories
        mock_memory_service.get_memories_by_timeframe.return_value = []

        # Execute
        result = use_case.execute()

        # Verify
        assert result.success is True
        assert result.memories_processed == 0
        assert result.memories_created == 0
        assert "No working memories" in result.summary

        # LLM should not be called
        assert not hasattr(use_case.llm_client, 'send_message') or \
               not use_case.llm_client.send_message.called

    def test_execute_calls_llm_with_context(
        self, use_case, mock_memory_service, mock_context_service, mock_llm_client
    ):
        """Test that LLM is called with proper context."""
        working_memories = [
            Memory(id="w1", content="Test", memory_type="working")
        ]
        mock_memory_service.get_memories_by_timeframe.return_value = working_memories
        mock_context_service.build_meso_loop_context.return_value = "Context here"

        mock_llm_client.send_message.return_value = LLMResponse(
            content="Reflection",
            model="claude",
            input_tokens=100,
            output_tokens=50,
            stop_reason="end_turn"
        )

        mock_memory_service.create_short_term_memory.return_value = Memory(
            id="st1", content="Reflection", memory_type="short_term"
        )

        use_case.execute()

        # Verify context was built
        mock_context_service.build_meso_loop_context.assert_called_once_with(hours_back=1)

        # Verify LLM was called with context
        llm_call = mock_llm_client.send_message.call_args
        prompt = llm_call[1]['prompt']
        assert "Reflect on recent memories:" in prompt
        assert "Context here" in prompt

    def test_execute_updates_state(
        self, use_case, mock_memory_service, mock_state_service, mock_llm_client
    ):
        """Test that agent state is updated after meso-loop."""
        working_memories = [Memory(id="w1", content="Test", memory_type="working")]
        mock_memory_service.get_memories_by_timeframe.return_value = working_memories

        mock_llm_client.send_message.return_value = LLMResponse(
            content="Reflection",
            model="claude",
            input_tokens=100,
            output_tokens=50,
            stop_reason="end_turn"
        )

        mock_memory_service.create_short_term_memory.return_value = Memory(
            id="st1", content="Reflection", memory_type="short_term"
        )

        use_case.execute()

        # Verify state was updated
        mock_state_service.get_current_state.assert_called_once()
        mock_state_service.update_after_meso_loop.assert_called_once()

    def test_execute_links_memories(
        self, use_case, mock_memory_service, mock_llm_client
    ):
        """Test that working memories are linked to short-term summary."""
        working_memories = [
            Memory(id="w1", content="M1", memory_type="working"),
            Memory(id="w2", content="M2", memory_type="working"),
        ]
        mock_memory_service.get_memories_by_timeframe.return_value = working_memories

        mock_llm_client.send_message.return_value = LLMResponse(
            content="Summary",
            model="claude",
            input_tokens=100,
            output_tokens=50,
            stop_reason="end_turn"
        )

        short_term = Memory(id="st_123", content="Summary", memory_type="short_term")
        mock_memory_service.create_short_term_memory.return_value = short_term

        use_case.execute()

        # Verify linking was called for each working memory
        assert mock_memory_service.memory_repo.link_memories.call_count == 2

    def test_execute_error_handling(self, use_case, mock_memory_service, mock_llm_client):
        """Test error handling in meso-loop."""
        working_memories = [Memory(id="w1", content="Test", memory_type="working")]
        mock_memory_service.get_memories_by_timeframe.return_value = working_memories

        # Make LLM fail
        mock_llm_client.send_message.side_effect = Exception("API Error")

        result = use_case.execute()

        # Should return failed result
        assert result.success is False
        assert "API Error" in result.error_message
        assert result.memories_processed == 0


class TestRunMacroLoopUseCase:
    """Test RunMacroLoopUseCase."""

    @pytest.fixture
    def mock_memory_service(self):
        """Create mock memory service."""
        return Mock()

    @pytest.fixture
    def mock_context_service(self):
        """Create mock context service."""
        mock = Mock()
        mock.build_macro_loop_context.return_value = "Deep context"
        return mock

    @pytest.fixture
    def mock_state_service(self):
        """Create mock state service."""
        mock = Mock()
        mock.get_current_state.return_value = AgentState()
        return mock

    @pytest.fixture
    def mock_llm_client(self):
        """Create mock LLM client."""
        return Mock()

    @pytest.fixture
    def mock_logger(self):
        """Create mock logger."""
        return Mock()

    @pytest.fixture
    def use_case(
        self,
        mock_memory_service,
        mock_context_service,
        mock_state_service,
        mock_llm_client,
        mock_logger
    ):
        """Create RunMacroLoopUseCase with mocked dependencies."""
        return RunMacroLoopUseCase(
            memory_service=mock_memory_service,
            context_service=mock_context_service,
            state_service=mock_state_service,
            llm_client=mock_llm_client,
            logger=mock_logger,
            macro_loop_prompt="Deep reflection prompt:"
        )

    def test_execute_with_short_term_memories(
        self, use_case, mock_memory_service, mock_llm_client
    ):
        """Test macro-loop with short-term memories."""
        # Setup
        short_term_memories = [
            Memory(id="st1", content="Summary 1", memory_type="short_term"),
            Memory(id="st2", content="Summary 2", memory_type="short_term"),
        ]
        mock_memory_service.get_memories_by_timeframe.return_value = short_term_memories

        # Mock LLM deep reflection
        mock_llm_client.send_message.return_value = LLMResponse(
            content="Deep insight: User is interested in learning",
            model="claude",
            input_tokens=500,
            output_tokens=150,
            stop_reason="end_turn"
        )

        # Mock long-term memory creation
        long_term = Memory(
            id="lt_123",
            content="Deep insight: User is interested in learning",
            memory_type="long_term"
        )
        mock_memory_service.create_long_term_memory.return_value = long_term

        # Execute
        result = use_case.execute()

        # Verify
        assert result.success is True
        assert result.loop_type == "macro"
        assert result.memories_processed == 2
        assert result.memories_created == 1
        assert result.tokens_used == 650

    def test_execute_with_no_memories(self, use_case, mock_memory_service):
        """Test macro-loop when no short-term memories exist."""
        mock_memory_service.get_memories_by_timeframe.return_value = []

        result = use_case.execute()

        assert result.success is True
        assert result.memories_processed == 0
        assert "No short-term memories" in result.summary

    def test_execute_uses_higher_temperature(
        self, use_case, mock_memory_service, mock_llm_client
    ):
        """Test that macro-loop uses higher temperature for creativity."""
        short_term = [Memory(id="st1", content="Test", memory_type="short_term")]
        mock_memory_service.get_memories_by_timeframe.return_value = short_term

        mock_llm_client.send_message.return_value = LLMResponse(
            content="Insight",
            model="claude",
            input_tokens=100,
            output_tokens=50,
            stop_reason="end_turn"
        )

        mock_memory_service.create_long_term_memory.return_value = Memory(
            id="lt1", content="Insight", memory_type="long_term"
        )

        use_case.execute()

        # Verify temperature parameter
        llm_call = mock_llm_client.send_message.call_args
        assert llm_call[1]['temperature'] == 0.9

    def test_execute_builds_macro_context(
        self, use_case, mock_memory_service, mock_context_service, mock_llm_client
    ):
        """Test that macro context is built properly."""
        short_term = [Memory(id="st1", content="Test", memory_type="short_term")]
        mock_memory_service.get_memories_by_timeframe.return_value = short_term

        mock_llm_client.send_message.return_value = LLMResponse(
            content="Insight",
            model="claude",
            input_tokens=100,
            output_tokens=50,
            stop_reason="end_turn"
        )

        mock_memory_service.create_long_term_memory.return_value = Memory(
            id="lt1", content="Insight", memory_type="long_term"
        )

        use_case.execute()

        # Verify context built for macro-loop (1 day back)
        mock_context_service.build_macro_loop_context.assert_called_once_with(days_back=1)

    def test_execute_creates_long_term_memory_with_high_importance(
        self, use_case, mock_memory_service, mock_llm_client
    ):
        """Test that long-term memories have high importance."""
        short_term = [Memory(id="st1", content="Test", memory_type="short_term")]
        mock_memory_service.get_memories_by_timeframe.return_value = short_term

        mock_llm_client.send_message.return_value = LLMResponse(
            content="Deep insight",
            model="claude",
            input_tokens=100,
            output_tokens=50,
            stop_reason="end_turn"
        )

        mock_memory_service.create_long_term_memory.return_value = Memory(
            id="lt1", content="Deep insight", memory_type="long_term"
        )

        use_case.execute()

        # Check that long-term memory was created with importance 9
        create_call = mock_memory_service.create_long_term_memory.call_args
        assert create_call[1]['importance'] == 9

    def test_execute_updates_state_with_emotional_delta(
        self, use_case, mock_memory_service, mock_state_service, mock_llm_client
    ):
        """Test that macro-loop applies emotional adjustments."""
        short_term = [Memory(id="st1", content="Test", memory_type="short_term")]
        mock_memory_service.get_memories_by_timeframe.return_value = short_term

        mock_llm_client.send_message.return_value = LLMResponse(
            content="Insight",
            model="claude",
            input_tokens=100,
            output_tokens=50,
            stop_reason="end_turn"
        )

        mock_memory_service.create_long_term_memory.return_value = Memory(
            id="lt1", content="Insight", memory_type="long_term"
        )

        use_case.execute()

        # Verify state update was called with emotional delta
        update_call = mock_state_service.update_after_macro_loop.call_args
        emotional_delta = update_call[0][1]

        assert emotional_delta['energy'] == -0.1  # Tiring
        assert emotional_delta['valence'] == 0.1  # Satisfying
        assert emotional_delta['focus'] == 0.1  # Increases clarity

    def test_execute_links_short_term_to_long_term(
        self, use_case, mock_memory_service, mock_llm_client
    ):
        """Test that short-term memories are linked to long-term summary."""
        short_term = [
            Memory(id="st1", content="S1", memory_type="short_term"),
            Memory(id="st2", content="S2", memory_type="short_term"),
        ]
        mock_memory_service.get_memories_by_timeframe.return_value = short_term

        mock_llm_client.send_message.return_value = LLMResponse(
            content="Insight",
            model="claude",
            input_tokens=100,
            output_tokens=50,
            stop_reason="end_turn"
        )

        long_term = Memory(id="lt_123", content="Insight", memory_type="long_term")
        mock_memory_service.create_long_term_memory.return_value = long_term

        use_case.execute()

        # Should link both short-term memories
        assert mock_memory_service.memory_repo.link_memories.call_count == 2
