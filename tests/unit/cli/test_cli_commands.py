"""Unit tests for CLI commands."""

import pytest
from click.testing import CliRunner
from unittest.mock import Mock, patch, MagicMock

from dmn.main import cli, init, loop, memory
from dmn.domain.entities.state import AgentState
from dmn.domain.value_objects.emotional_state import EmotionalState
from dmn.domain.value_objects.loop_result import LoopResult
from datetime import datetime


class TestInitCommand:
    """Test dmn init command."""

    @pytest.fixture
    def runner(self):
        """Create Click CLI runner."""
        return CliRunner()

    @patch('dmn.main.get_container')
    def test_init_success(self, mock_get_container, runner):
        """Test successful initialization."""
        # Setup mocks
        mock_container = Mock()
        mock_container.settings.database.path = "data/test.db"
        mock_get_container.return_value = mock_container

        # Run command
        result = runner.invoke(init)

        # Verify
        assert result.exit_code == 0
        assert "Database initialized" in result.output
        assert "Agent state initialized" in result.output
        assert "DMN system ready" in result.output

        # Verify initialization was called
        mock_container.db_connection.initialize.assert_called_once()
        mock_container.state_service.initialize_if_needed.assert_called_once()

    @patch('dmn.main.get_container')
    def test_init_failure(self, mock_get_container, runner):
        """Test initialization failure handling."""
        mock_container = Mock()
        mock_container.db_connection.initialize.side_effect = Exception("DB Error")
        mock_get_container.return_value = mock_container

        result = runner.invoke(init)

        assert result.exit_code != 0
        assert "failed" in result.output.lower()


class TestLoopCommands:
    """Test dmn loop commands."""

    @pytest.fixture
    def runner(self):
        """Create Click CLI runner."""
        return CliRunner()

    @patch('dmn.main.get_container')
    def test_loop_meso_success(self, mock_get_container, runner):
        """Test successful meso-loop execution."""
        # Setup mocks
        mock_container = Mock()
        loop_result = LoopResult(
            loop_type="meso",
            executed_at=datetime.now(),
            success=True,
            summary="Test summary",
            memories_processed=10,
            memories_created=1,
            tokens_used=500
        )
        mock_container.run_meso_loop.execute.return_value = loop_result
        mock_get_container.return_value = mock_container

        # Run command
        result = runner.invoke(loop, ['meso'])

        # Verify
        assert result.exit_code == 0
        assert "completed successfully" in result.output
        assert "Memories processed: 10" in result.output
        assert "Memories created: 1" in result.output
        assert "Tokens used: 500" in result.output
        assert "Test summary" in result.output

    @patch('dmn.main.get_container')
    def test_loop_meso_failure(self, mock_get_container, runner):
        """Test meso-loop failure."""
        mock_container = Mock()
        loop_result = LoopResult(
            loop_type="meso",
            executed_at=datetime.now(),
            success=False,
            error_message="LLM API failed",
            memories_processed=0,
            memories_created=0,
            tokens_used=0
        )
        mock_container.run_meso_loop.execute.return_value = loop_result
        mock_get_container.return_value = mock_container

        result = runner.invoke(loop, ['meso'])

        assert "failed" in result.output.lower()
        assert "LLM API failed" in result.output

    @patch('dmn.main.get_container')
    def test_loop_macro_success(self, mock_get_container, runner):
        """Test successful macro-loop execution."""
        mock_container = Mock()
        loop_result = LoopResult(
            loop_type="macro",
            executed_at=datetime.now(),
            success=True,
            summary="Deep insights",
            memories_processed=5,
            memories_created=1,
            tokens_used=1000
        )
        mock_container.run_macro_loop.execute.return_value = loop_result
        mock_get_container.return_value = mock_container

        result = runner.invoke(loop, ['macro'])

        assert result.exit_code == 0
        assert "completed successfully" in result.output
        assert "Deep insights" in result.output

    @patch('dmn.main.get_container')
    def test_loop_status(self, mock_get_container, runner):
        """Test loop status command."""
        mock_container = Mock()
        state = AgentState(
            emotional_state=EmotionalState(),
            last_meso_loop=datetime(2026, 1, 3, 10, 0),
            last_macro_loop=datetime(2026, 1, 2, 0, 0),
            meso_loop_count=10,
            macro_loop_count=3
        )
        mock_container.state_service.get_current_state.return_value = state
        mock_get_container.return_value = mock_container

        result = runner.invoke(loop, ['status'])

        assert result.exit_code == 0
        assert "Loop Status" in result.output
        assert "Meso-loops executed: 10" in result.output
        assert "Macro-loops executed: 3" in result.output
        assert "2026-01-03" in result.output

    @patch('dmn.main.get_container')
    def test_loop_status_never_run(self, mock_get_container, runner):
        """Test loop status when loops never ran."""
        mock_container = Mock()
        state = AgentState(
            emotional_state=EmotionalState(),
            last_meso_loop=None,
            last_macro_loop=None,
            meso_loop_count=0,
            macro_loop_count=0
        )
        mock_container.state_service.get_current_state.return_value = state
        mock_get_container.return_value = mock_container

        result = runner.invoke(loop, ['status'])

        assert "Never" in result.output


class TestMemoryCommands:
    """Test dmn memory commands."""

    @pytest.fixture
    def runner(self):
        """Create Click CLI runner."""
        return CliRunner()

    @patch('dmn.main.get_container')
    def test_memory_list(self, mock_get_container, runner):
        """Test memory list command."""
        from dmn.domain.entities.memory import Memory

        mock_container = Mock()
        memories = [
            Memory(
                id="mem_1",
                content="Test memory 1",
                memory_type="working",
                importance=7,
                tags=["test"],
                created_at=datetime(2026, 1, 3, 10, 0)
            ),
            Memory(
                id="mem_2",
                content="Test memory 2",
                memory_type="short_term",
                importance=8,
                created_at=datetime(2026, 1, 3, 9, 0)
            ),
        ]
        mock_container.memory_repo.get_recent.return_value = memories
        mock_get_container.return_value = mock_container

        result = runner.invoke(memory, ['list'])

        assert result.exit_code == 0
        assert "Recent Memories (2)" in result.output
        assert "mem_1" in result.output
        assert "WORKING" in result.output
        assert "Importance: 7/10" in result.output
        assert "Tags: test" in result.output
        assert "Test memory 1" in result.output

    @patch('dmn.main.get_container')
    def test_memory_list_with_limit(self, mock_get_container, runner):
        """Test memory list with limit option."""
        mock_container = Mock()
        mock_container.memory_repo.get_recent.return_value = []
        mock_get_container.return_value = mock_container

        result = runner.invoke(memory, ['list', '--limit', '5'])

        assert result.exit_code == 0
        # Verify limit was passed
        call_args = mock_container.memory_repo.get_recent.call_args
        assert call_args[0][0] == 5

    @patch('dmn.main.get_container')
    def test_memory_list_with_type_filter(self, mock_get_container, runner):
        """Test memory list with type filter."""
        mock_container = Mock()
        mock_container.memory_repo.get_recent.return_value = []
        mock_get_container.return_value = mock_container

        result = runner.invoke(memory, ['list', '--type', 'long_term'])

        assert result.exit_code == 0
        call_args = mock_container.memory_repo.get_recent.call_args
        assert call_args[1]['memory_type'] == 'long_term'

    @patch('dmn.main.get_container')
    def test_memory_list_empty(self, mock_get_container, runner):
        """Test memory list when no memories."""
        mock_container = Mock()
        mock_container.memory_repo.get_recent.return_value = []
        mock_get_container.return_value = mock_container

        result = runner.invoke(memory, ['list'])

        assert "No memories found" in result.output

    @patch('dmn.main.get_container')
    def test_memory_stats(self, mock_get_container, runner):
        """Test memory stats command."""
        mock_container = Mock()

        # Mock stats
        mock_container.memory_service.get_memory_stats.return_value = {
            'working': 10,
            'short_term': 5,
            'long_term': 3,
            'semantic': 0
        }

        # Mock state
        state = AgentState(
            emotional_state=EmotionalState(energy=0.7, valence=0.8, focus=0.6),
            total_memories=18,
            conversation_count=25
        )
        mock_container.state_service.get_current_state.return_value = state
        mock_get_container.return_value = mock_container

        result = runner.invoke(memory, ['stats'])

        assert result.exit_code == 0
        assert "Memory Statistics" in result.output
        assert "Working memories: 10" in result.output
        assert "Short-term memories: 5" in result.output
        assert "Long-term memories: 3" in result.output
        assert "Total: 18" in result.output
        assert "Conversations: 25" in result.output
        assert "Energy: 0.70" in result.output

    @patch('dmn.main.get_container')
    def test_memory_search_by_tag(self, mock_get_container, runner):
        """Test memory search by tag."""
        from dmn.domain.entities.memory import Memory

        mock_container = Mock()
        memories = [
            Memory(
                id="mem_1",
                content="Tagged memory",
                memory_type="working",
                tags=["important"],
                created_at=datetime(2026, 1, 3, 10, 0)
            )
        ]
        mock_container.memory_repo.find_by_tag.return_value = memories
        mock_get_container.return_value = mock_container

        result = runner.invoke(memory, ['search', 'test_query', '--tag', 'important'])

        assert result.exit_code == 0
        assert "Found 1 memories" in result.output
        assert "Tagged memory" in result.output

        # Verify search was called with correct tag
        mock_container.memory_repo.find_by_tag.assert_called_once_with('important')

    @patch('dmn.main.get_container')
    def test_memory_search_no_results(self, mock_get_container, runner):
        """Test memory search with no results."""
        mock_container = Mock()
        mock_container.memory_repo.find_by_tag.return_value = []
        mock_get_container.return_value = mock_container

        result = runner.invoke(memory, ['search', 'query', '--tag', 'nonexistent'])

        assert "No memories found" in result.output


class TestChatCommand:
    """Test dmn chat command (basic tests)."""

    @pytest.fixture
    def runner(self):
        """Create Click CLI runner."""
        return CliRunner()

    @patch('dmn.main.get_container')
    def test_chat_new_session(self, mock_get_container, runner):
        """Test starting a new chat session."""
        from dmn.domain.entities.session import Session

        mock_container = Mock()
        mock_container.session_repo.find_active.return_value = None
        mock_get_container.return_value = mock_container

        # Simulate user typing 'exit' immediately
        result = runner.invoke(cli, ['chat', '--new'], input='exit\n')

        assert result.exit_code == 0
        assert "DMN Chat" in result.output
        assert "Goodbye" in result.output

    @patch('dmn.main.get_container')
    def test_chat_resume_session(self, mock_get_container, runner):
        """Test resuming an existing session."""
        from dmn.domain.entities.session import Session

        mock_container = Mock()
        existing_session = Session(id="sess_123", message_count=5)
        mock_container.session_repo.find_by_id.return_value = existing_session
        mock_get_container.return_value = mock_container

        result = runner.invoke(cli, ['chat', '--session', 'sess_123'], input='quit\n')

        assert "Session: sess_123" in result.output
        assert "Messages: 5" in result.output
