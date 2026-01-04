"""Unit tests for Memory entity."""

import pytest
from datetime import datetime

from dmn.domain.entities.memory import Memory


class TestMemoryEntity:
    """Test Memory entity business logic."""

    def test_create_memory_with_defaults(self):
        """Test creating a memory with default values."""
        memory = Memory(
            content="Test memory content",
            memory_type="working"
        )

        assert memory.content == "Test memory content"
        assert memory.memory_type == "working"
        assert memory.importance == 5  # Default
        assert memory.tags == []
        assert memory.entities == []
        assert memory.id.startswith("mem_")
        assert isinstance(memory.created_at, datetime)

    def test_create_memory_with_custom_values(self):
        """Test creating memory with custom values."""
        memory = Memory(
            content="Important memory",
            memory_type="long_term",
            importance=9,
            tags=["important", "test"],
            source="macro_loop"
        )

        assert memory.importance == 9
        assert memory.tags == ["important", "test"]
        assert memory.source == "macro_loop"
        assert memory.memory_type == "long_term"

    def test_invalid_memory_type_raises_error(self):
        """Test that invalid memory type raises ValueError."""
        with pytest.raises(ValueError, match="Invalid memory_type"):
            Memory(
                content="Test",
                memory_type="invalid_type"
            )

    def test_invalid_importance_raises_error(self):
        """Test that importance out of range raises ValueError."""
        with pytest.raises(ValueError, match="Importance must be between 0 and 10"):
            Memory(
                content="Test",
                memory_type="working",
                importance=15
            )

        with pytest.raises(ValueError, match="Importance must be between 0 and 10"):
            Memory(
                content="Test",
                memory_type="working",
                importance=-1
            )

    def test_empty_content_raises_error(self):
        """Test that empty content raises ValueError."""
        with pytest.raises(ValueError, match="content cannot be empty"):
            Memory(
                content="",
                memory_type="working"
            )

        with pytest.raises(ValueError, match="content cannot be empty"):
            Memory(
                content="   ",  # Only whitespace
                memory_type="working"
            )

    def test_add_tag(self):
        """Test adding tags to memory."""
        memory = Memory(content="Test", memory_type="working")

        memory.add_tag("important")
        assert "important" in memory.tags

        # Adding duplicate tag should not create duplicate
        memory.add_tag("important")
        assert memory.tags.count("important") == 1

    def test_remove_tag(self):
        """Test removing tags from memory."""
        memory = Memory(
            content="Test",
            memory_type="working",
            tags=["tag1", "tag2"]
        )

        result = memory.remove_tag("tag1")
        assert result is True
        assert "tag1" not in memory.tags
        assert "tag2" in memory.tags

        # Removing non-existent tag returns False
        result = memory.remove_tag("nonexistent")
        assert result is False

    def test_add_entity(self):
        """Test adding entities to memory."""
        memory = Memory(content="Test", memory_type="working")

        memory.add_entity("John Doe", "person")
        assert ("John Doe", "person") in memory.entities

        # Adding duplicate entity should not create duplicate
        memory.add_entity("John Doe", "person")
        assert memory.entities.count(("John Doe", "person")) == 1

    def test_update_summary(self):
        """Test updating memory summary."""
        memory = Memory(content="Test", memory_type="working")

        assert memory.summary is None

        memory.update_summary("This is a summary")
        assert memory.summary == "This is a summary"

    def test_update_importance(self):
        """Test updating importance with validation."""
        memory = Memory(content="Test", memory_type="working", importance=5)

        memory.update_importance(8)
        assert memory.importance == 8

        with pytest.raises(ValueError):
            memory.update_importance(11)

    def test_memory_type_checks(self):
        """Test memory type checking methods."""
        working = Memory(content="Test", memory_type="working")
        short_term = Memory(content="Test", memory_type="short_term")
        long_term = Memory(content="Test", memory_type="long_term")
        semantic = Memory(content="Test", memory_type="semantic")

        assert working.is_working_memory() is True
        assert working.is_short_term() is False

        assert short_term.is_short_term() is True
        assert short_term.is_long_term() is False

        assert long_term.is_long_term() is True
        assert long_term.is_semantic() is False

        assert semantic.is_semantic() is True
        assert semantic.is_working_memory() is False

    def test_memory_repr(self):
        """Test string representation."""
        memory = Memory(
            content="This is a test memory with some content",
            memory_type="working",
            importance=7
        )

        repr_str = repr(memory)
        assert "mem_" in repr_str
        assert "working" in repr_str
        assert "importance=7" in repr_str
        assert "This is a test memory" in repr_str
