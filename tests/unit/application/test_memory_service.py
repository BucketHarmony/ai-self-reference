"""Unit tests for MemoryService."""

import pytest
from unittest.mock import Mock, MagicMock
from datetime import datetime, timedelta

from dmn.application.services.memory_service import MemoryService
from dmn.domain.entities.memory import Memory
from dmn.application.ports.llm_client import LLMResponse


class TestMemoryService:
    """Test MemoryService application logic."""

    @pytest.fixture
    def mock_memory_repo(self):
        """Create mock memory repository."""
        return Mock()

    @pytest.fixture
    def mock_llm_client(self):
        """Create mock LLM client."""
        return Mock()

    @pytest.fixture
    def mock_logger(self):
        """Create mock logger."""
        return Mock()

    @pytest.fixture
    def memory_service(self, mock_memory_repo, mock_llm_client, mock_logger):
        """Create MemoryService with mocked dependencies."""
        return MemoryService(
            memory_repo=mock_memory_repo,
            llm_client=mock_llm_client,
            logger=mock_logger
        )

    def test_create_working_memory(self, memory_service, mock_memory_repo):
        """Test creating a working memory."""
        # Setup
        mock_memory_repo.save.return_value = Memory(
            id="mem_123",
            content="User: Hello",
            memory_type="working"
        )

        # Execute
        memory = memory_service.create_working_memory(
            content="Hello",
            source="conversation",
            session_id="sess_456",
            tags=["greeting"],
            importance=5
        )

        # Verify
        assert memory.id == "mem_123"
        mock_memory_repo.save.assert_called_once()

        # Check the memory that was saved
        saved_memory = mock_memory_repo.save.call_args[0][0]
        assert saved_memory.content == "Hello"
        assert saved_memory.memory_type == "working"
        assert saved_memory.source == "conversation"
        assert saved_memory.session_id == "sess_456"
        assert "greeting" in saved_memory.tags
        assert saved_memory.importance == 5

    def test_create_short_term_memory(self, memory_service, mock_memory_repo):
        """Test creating a short-term memory."""
        mock_memory_repo.save.return_value = Memory(
            id="mem_short",
            content="Summary of conversation",
            memory_type="short_term"
        )

        memory = memory_service.create_short_term_memory(
            content="Summary of conversation",
            source="meso_loop",
            tags=["reflection"],
            importance=7
        )

        assert memory.memory_type == "short_term"
        saved_memory = mock_memory_repo.save.call_args[0][0]
        assert saved_memory.importance == 7
        assert "reflection" in saved_memory.tags

    def test_create_long_term_memory(self, memory_service, mock_memory_repo):
        """Test creating a long-term memory."""
        mock_memory_repo.save.return_value = Memory(
            id="mem_long",
            content="Deep insight",
            memory_type="long_term"
        )

        memory = memory_service.create_long_term_memory(
            content="Deep insight",
            source="macro_loop",
            importance=9
        )

        assert memory.memory_type == "long_term"
        saved_memory = mock_memory_repo.save.call_args[0][0]
        assert saved_memory.importance == 9

    def test_get_recent_working_memories(self, memory_service, mock_memory_repo):
        """Test retrieving recent working memories."""
        # Setup
        mock_memories = [
            Memory(id="m1", content="Memory 1", memory_type="working"),
            Memory(id="m2", content="Memory 2", memory_type="working"),
        ]
        mock_memory_repo.get_recent.return_value = mock_memories

        # Execute
        memories = memory_service.get_recent_working_memories(limit=10)

        # Verify
        assert len(memories) == 2
        mock_memory_repo.get_recent.assert_called_once_with(10, memory_type="working")

    def test_get_recent_working_memories_by_session(self, memory_service, mock_memory_repo):
        """Test retrieving working memories filtered by session."""
        # Setup
        mock_memories = [
            Memory(id="m1", content="M1", memory_type="working", session_id="sess_1"),
            Memory(id="m2", content="M2", memory_type="short_term", session_id="sess_1"),
            Memory(id="m3", content="M3", memory_type="working", session_id="sess_1"),
        ]
        mock_memory_repo.find_by_session.return_value = mock_memories

        # Execute
        memories = memory_service.get_recent_working_memories(
            limit=10,
            session_id="sess_1"
        )

        # Verify - should only return working memories
        assert len(memories) == 2
        assert all(m.is_working_memory() for m in memories)
        mock_memory_repo.find_by_session.assert_called_once_with("sess_1")

    def test_get_memories_by_timeframe(self, memory_service, mock_memory_repo):
        """Test retrieving memories by timeframe."""
        # Setup
        mock_memory_repo.find_by_timeframe.return_value = []

        # Execute
        memories = memory_service.get_memories_by_timeframe(
            hours_ago=2,
            memory_type="working"
        )

        # Verify
        mock_memory_repo.find_by_timeframe.assert_called_once()
        call_args = mock_memory_repo.find_by_timeframe.call_args[0]

        # Check that start and end times are correct
        start, end, mem_type = call_args
        assert mem_type == "working"
        assert isinstance(start, datetime)
        assert isinstance(end, datetime)
        # Should be approximately 2 hours difference
        assert (end - start).total_seconds() > 7000  # ~2 hours

    def test_compress_working_to_short_term(self, memory_service, mock_memory_repo, mock_llm_client):
        """Test compressing working memories into short-term."""
        # Setup
        working_memories = [
            Memory(id="w1", content="User said hello", memory_type="working"),
            Memory(id="w2", content="I responded with greeting", memory_type="working"),
        ]

        # Mock LLM response
        mock_llm_client.send_message.return_value = LLMResponse(
            content="Summary: Exchanged greetings",
            model="claude",
            input_tokens=100,
            output_tokens=20,
            stop_reason="end_turn"
        )

        # Mock repository save
        mock_memory_repo.save.return_value = Memory(
            id="short_123",
            content="Summary: Exchanged greetings",
            memory_type="short_term"
        )

        # Execute
        short_term = memory_service.compress_working_to_short_term(
            working_memories=working_memories,
            compression_prompt="Summarize these memories:"
        )

        # Verify
        assert short_term.memory_type == "short_term"
        assert "Summary" in short_term.content

        # Verify LLM was called with working memories in prompt
        mock_llm_client.send_message.assert_called_once()
        call_args = mock_llm_client.send_message.call_args
        prompt = call_args[1]['prompt']
        assert "User said hello" in prompt
        assert "I responded with greeting" in prompt

        # Verify memories were linked
        assert mock_memory_repo.link_memories.call_count == 2

    def test_compress_empty_memories_raises_error(self, memory_service):
        """Test that compressing empty list raises error."""
        with pytest.raises(ValueError, match="No working memories to compress"):
            memory_service.compress_working_to_short_term(
                working_memories=[],
                compression_prompt="Summarize:"
            )

    def test_find_by_tag(self, memory_service, mock_memory_repo):
        """Test finding memories by tag."""
        mock_memory_repo.find_by_tag.return_value = [
            Memory(id="m1", content="Tagged", memory_type="working", tags=["test"])
        ]

        memories = memory_service.find_by_tag("test")

        assert len(memories) == 1
        mock_memory_repo.find_by_tag.assert_called_once_with("test")

    def test_find_by_session(self, memory_service, mock_memory_repo):
        """Test finding memories by session."""
        mock_memory_repo.find_by_session.return_value = [
            Memory(id="m1", content="Session mem", memory_type="working")
        ]

        memories = memory_service.find_by_session("sess_123")

        assert len(memories) == 1
        mock_memory_repo.find_by_session.assert_called_once_with("sess_123")

    def test_update_memory(self, memory_service, mock_memory_repo):
        """Test updating a memory."""
        memory = Memory(id="m1", content="Original", memory_type="working")
        mock_memory_repo.update.return_value = memory

        updated = memory_service.update_memory(memory)

        assert updated.id == "m1"
        mock_memory_repo.update.assert_called_once_with(memory)

    def test_delete_memory(self, memory_service, mock_memory_repo):
        """Test deleting a memory."""
        mock_memory_repo.delete.return_value = True

        result = memory_service.delete_memory("mem_123")

        assert result is True
        mock_memory_repo.delete.assert_called_once_with("mem_123")

    def test_get_memory_stats(self, memory_service, mock_memory_repo):
        """Test getting memory statistics."""
        # Setup
        mock_memory_repo.count_by_type.side_effect = lambda t: {
            "working": 10,
            "short_term": 5,
            "long_term": 3,
            "semantic": 0
        }[t]

        # Execute
        stats = memory_service.get_memory_stats()

        # Verify
        assert stats["working"] == 10
        assert stats["short_term"] == 5
        assert stats["long_term"] == 3
        assert stats["semantic"] == 0
        assert mock_memory_repo.count_by_type.call_count == 4

    def test_audit_logging_on_create(self, memory_service, mock_memory_repo, mock_logger):
        """Test that memory creation is logged for audit."""
        mock_memory_repo.save.return_value = Memory(
            id="mem_123",
            content="Test",
            memory_type="working"
        )

        memory_service.create_working_memory("Test content")

        # Verify audit log was called
        mock_logger.audit.assert_called_once()
        audit_call = mock_logger.audit.call_args
        # audit is called with (event_type, details_dict)
        assert audit_call[0][0] == "memory_created"
        details = audit_call[0][1] if len(audit_call[0]) > 1 else audit_call[1]
        assert details["memory_id"] == "mem_123"
        assert details["memory_type"] == "working"
