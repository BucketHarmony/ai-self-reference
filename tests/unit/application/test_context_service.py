"""Unit tests for ContextService."""

import pytest
from unittest.mock import Mock
from datetime import datetime, timedelta

from dmn.application.services.context_service import ContextService
from dmn.domain.entities.memory import Memory
from dmn.domain.entities.state import AgentState
from dmn.domain.value_objects.emotional_state import EmotionalState


class TestContextService:
    """Test ContextService application logic."""

    @pytest.fixture
    def mock_memory_repo(self):
        """Create mock memory repository."""
        return Mock()

    @pytest.fixture
    def mock_state_repo(self):
        """Create mock state repository."""
        return Mock()

    @pytest.fixture
    def mock_session_repo(self):
        """Create mock session repository."""
        return Mock()

    @pytest.fixture
    def mock_llm_client(self):
        """Create mock LLM client."""
        mock = Mock()
        # Default token counting returns reasonable values
        mock.count_tokens.return_value = 100
        return mock

    @pytest.fixture
    def context_service(
        self, mock_memory_repo, mock_state_repo, mock_session_repo, mock_llm_client
    ):
        """Create ContextService with mocked dependencies."""
        return ContextService(
            memory_repo=mock_memory_repo,
            state_repo=mock_state_repo,
            session_repo=mock_session_repo,
            llm_client=mock_llm_client
        )

    @pytest.fixture
    def sample_state(self):
        """Create sample agent state."""
        return AgentState(
            emotional_state=EmotionalState(energy=0.7, valence=0.8, focus=0.6),
            conversation_count=15,
            total_memories=100,
            meso_loop_count=10,
            macro_loop_count=3
        )

    def test_build_conversation_context(
        self, context_service, mock_memory_repo, mock_state_repo, sample_state
    ):
        """Test building conversation context."""
        # Setup
        mock_state_repo.load.return_value = sample_state

        # Mock session memories (working)
        session_memories = [
            Memory(id="w1", content="User: Hello", memory_type="working", session_id="sess_1"),
            Memory(id="w2", content="Assistant: Hi there!", memory_type="working", session_id="sess_1"),
        ]
        mock_memory_repo.find_by_session.return_value = session_memories

        # Mock recent short-term and long-term
        mock_memory_repo.get_recent.side_effect = [
            [Memory(id="st1", content="Summary of yesterday", memory_type="short_term")],
            [Memory(id="lt1", content="User prefers Python", memory_type="long_term")]
        ]

        # Execute
        context = context_service.build_conversation_context(
            session_id="sess_1",
            max_tokens=50000
        )

        # Verify
        assert isinstance(context, str)
        assert "Current State" in context
        assert "Energy: 0.70" in context
        assert "Valence: 0.80" in context
        assert "Recent Conversation" in context
        assert "Hello" in context
        assert "Hi there" in context

    def test_build_conversation_context_truncates_working_memories(
        self, context_service, mock_memory_repo, mock_state_repo, sample_state
    ):
        """Test that only max_working_memories are included."""
        mock_state_repo.load.return_value = sample_state

        # Create many working memories
        many_memories = [
            Memory(id=f"w{i}", content=f"Memory {i}", memory_type="working", session_id="sess_1")
            for i in range(50)
        ]
        mock_memory_repo.find_by_session.return_value = many_memories
        mock_memory_repo.get_recent.return_value = []

        # Build with limit of 10
        context = context_service.build_conversation_context(
            session_id="sess_1",
            max_working_memories=10
        )

        # Should only include last 10
        # Count occurrences of "Memory" in context
        memory_count = context.count("Memory 4")  # Check for one of the last 10
        assert memory_count > 0
        # First memories should not be included
        assert "Memory 0" not in context
        assert "Memory 10" not in context

    def test_build_meso_loop_context(self, context_service, mock_memory_repo):
        """Test building meso-loop context."""
        # Setup - memories from last hour
        now = datetime.now()
        recent_memories = [
            Memory(
                id="w1",
                content="User asked about Python",
                memory_type="working",
                created_at=now - timedelta(minutes=30)
            ),
            Memory(
                id="w2",
                content="I explained list comprehensions",
                memory_type="working",
                created_at=now - timedelta(minutes=20)
            ),
        ]
        mock_memory_repo.find_by_timeframe.return_value = recent_memories

        # Execute
        context = context_service.build_meso_loop_context(hours_back=1)

        # Verify
        assert "Recent Working Memories" in context
        assert "Python" in context
        assert "list comprehensions" in context
        assert "1." in context  # Numbered list
        assert "2." in context

    def test_build_meso_loop_context_empty(self, context_service, mock_memory_repo):
        """Test meso-loop context when no memories."""
        mock_memory_repo.find_by_timeframe.return_value = []

        context = context_service.build_meso_loop_context(hours_back=1)

        assert "No recent working memories" in context

    def test_build_macro_loop_context(self, context_service, mock_memory_repo):
        """Test building macro-loop context."""
        # Setup - short-term from last day
        now = datetime.now()
        short_term = [
            Memory(
                id="st1",
                content="Summary of morning conversation",
                memory_type="short_term",
                created_at=now - timedelta(hours=12)
            ),
        ]
        long_term = [
            Memory(
                id="lt1",
                content="User is interested in AI",
                memory_type="long_term"
            ),
        ]

        mock_memory_repo.find_by_timeframe.return_value = short_term
        mock_memory_repo.get_recent.return_value = long_term

        # Execute
        context = context_service.build_macro_loop_context(days_back=1)

        # Verify
        assert "Short-Term Memories" in context
        assert "morning conversation" in context
        assert "Long-Term Context" in context
        assert "interested in AI" in context

    def test_format_state(self, context_service, sample_state):
        """Test state formatting."""
        formatted = context_service._format_state(sample_state)

        assert "Current State" in formatted
        assert "0.70" in formatted  # Energy
        assert "0.80" in formatted  # Valence
        assert "0.60" in formatted  # Focus
        assert "15" in formatted  # Conversations
        assert "100" in formatted  # Total memories

    def test_format_working_memories(self, context_service):
        """Test working memory formatting."""
        memories = [
            Memory(
                id="w1",
                content="Hello",
                memory_type="working",
                created_at=datetime(2026, 1, 3, 10, 30)
            ),
            Memory(
                id="w2",
                content="Hi",
                memory_type="working",
                created_at=datetime(2026, 1, 3, 10, 31)
            ),
        ]

        formatted = context_service._format_working_memories(memories)

        assert "Recent Conversation" in formatted
        assert "[10:30]" in formatted
        assert "Hello" in formatted
        assert "[10:31]" in formatted
        assert "Hi" in formatted

    def test_format_short_term_memories(self, context_service):
        """Test short-term memory formatting."""
        memories = [
            Memory(
                id="st1",
                content="Summary 1",
                summary="Short summary",
                memory_type="short_term",
                created_at=datetime(2026, 1, 3)
            ),
        ]

        formatted = context_service._format_short_term_memories(memories)

        assert "Recent Summaries" in formatted
        assert "[2026-01-03]" in formatted
        assert "Short summary" in formatted  # Uses summary if available

    def test_format_long_term_memories(self, context_service):
        """Test long-term memory formatting."""
        memories = [
            Memory(
                id="lt1",
                content="Long-term insight",
                memory_type="long_term"
            ),
        ]

        formatted = context_service._format_long_term_memories(memories)

        assert "Background Knowledge" in formatted
        assert "Long-term insight" in formatted
        assert "1." in formatted  # Numbered

    def test_truncate_context_when_over_limit(
        self, context_service, mock_llm_client
    ):
        """Test context truncation when over token limit."""
        # Mock token counter to return high value initially
        call_count = [0]

        def mock_count(text):
            call_count[0] += 1
            if call_count[0] == 1:
                return 60000  # Over limit
            else:
                return 40000  # Under limit after truncation

        mock_llm_client.count_tokens.side_effect = mock_count

        context_parts = [
            "Part 1" * 1000,  # Long text
            "Part 2" * 1000,
        ]

        truncated = context_service._truncate_context(context_parts, max_tokens=50000)

        # Should be truncated
        assert "[... context truncated ...]" in truncated
        # Should be shorter than original
        original_length = len("---".join(context_parts))
        assert len(truncated) < original_length

    def test_token_counting_uses_llm_client(
        self, context_service, mock_llm_client, mock_state_repo, mock_memory_repo
    ):
        """Test that token counting is delegated to LLM client."""
        mock_state_repo.load.return_value = AgentState()
        mock_memory_repo.find_by_session.return_value = []
        mock_memory_repo.get_recent.return_value = []
        mock_llm_client.count_tokens.return_value = 500

        context_service.build_conversation_context("sess_1")

        # Verify token counting was called
        assert mock_llm_client.count_tokens.called

    def test_build_context_includes_all_memory_types(
        self, context_service, mock_memory_repo, mock_state_repo, sample_state
    ):
        """Test that context includes working, short-term, and long-term."""
        mock_state_repo.load.return_value = sample_state

        working = [Memory(id="w1", content="Working", memory_type="working", session_id="s1")]
        short_term = [Memory(id="st1", content="Short term", memory_type="short_term")]
        long_term = [Memory(id="lt1", content="Long term", memory_type="long_term")]

        mock_memory_repo.find_by_session.return_value = working
        mock_memory_repo.get_recent.side_effect = [short_term, long_term]

        context = context_service.build_conversation_context("s1")

        assert "Working" in context
        assert "Short term" in context
        assert "Long term" in context
