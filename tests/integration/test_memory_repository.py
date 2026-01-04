"""Integration tests for SQLiteMemoryRepository."""

import pytest
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
import tempfile

from dmn.domain.entities.memory import Memory
from dmn.adapters.outbound.persistence.sqlite_memory_repository import SQLiteMemoryRepository
from dmn.infrastructure.database.connection import DatabaseConnection


@pytest.fixture
def test_db():
    """Create a temporary test database."""
    # Use temporary file
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
    db_path = temp_file.name
    temp_file.close()

    # Initialize database
    db_conn = DatabaseConnection(db_path)
    db_conn.initialize()

    yield db_conn.get_connection()

    # Cleanup
    db_conn.close()
    Path(db_path).unlink(missing_ok=True)


@pytest.fixture
def memory_repo(test_db):
    """Create memory repository with test database."""
    return SQLiteMemoryRepository(test_db)


class TestSQLiteMemoryRepository:
    """Integration tests for memory repository."""

    def test_save_and_retrieve_memory(self, memory_repo):
        """Test saving and retrieving a memory."""
        memory = Memory(
            content="Test memory content",
            memory_type="working",
            importance=7,
            tags=["test", "integration"],
            source="test"
        )

        # Save
        saved = memory_repo.save(memory)
        assert saved.id == memory.id

        # Retrieve
        retrieved = memory_repo.find_by_id(memory.id)
        assert retrieved is not None
        assert retrieved.content == "Test memory content"
        assert retrieved.importance == 7
        assert set(retrieved.tags) == {"test", "integration"}
        assert retrieved.memory_type == "working"

    def test_find_by_id_returns_none_for_nonexistent(self, memory_repo):
        """Test that find_by_id returns None for non-existent memory."""
        result = memory_repo.find_by_id("nonexistent_id")
        assert result is None

    def test_save_memory_with_entities(self, memory_repo):
        """Test saving memory with entities."""
        memory = Memory(
            content="John works at Acme Corp",
            memory_type="working"
        )
        memory.add_entity("John", "person")
        memory.add_entity("Acme Corp", "organization")

        saved = memory_repo.save(memory)
        retrieved = memory_repo.find_by_id(saved.id)

        assert ("John", "person") in retrieved.entities
        assert ("Acme Corp", "organization") in retrieved.entities

    def test_find_by_timeframe(self, memory_repo):
        """Test finding memories by timeframe."""
        now = datetime.now()
        past = now - timedelta(hours=2)
        future = now + timedelta(hours=2)

        # Create memories at different times
        old_memory = Memory(content="Old", memory_type="working")
        old_memory.created_at = past
        memory_repo.save(old_memory)

        recent_memory = Memory(content="Recent", memory_type="working")
        recent_memory.created_at = now
        memory_repo.save(recent_memory)

        # Find memories in timeframe
        start = now - timedelta(hours=1)
        end = future

        memories = memory_repo.find_by_timeframe(start, end)

        assert len(memories) == 1
        assert memories[0].content == "Recent"

    def test_find_by_tag(self, memory_repo):
        """Test finding memories by tag."""
        mem1 = Memory(content="Tagged 1", memory_type="working", tags=["important"])
        mem2 = Memory(content="Tagged 2", memory_type="working", tags=["important", "urgent"])
        mem3 = Memory(content="Not tagged", memory_type="working", tags=["other"])

        memory_repo.save(mem1)
        memory_repo.save(mem2)
        memory_repo.save(mem3)

        important_memories = memory_repo.find_by_tag("important")

        assert len(important_memories) == 2
        contents = [m.content for m in important_memories]
        assert "Tagged 1" in contents
        assert "Tagged 2" in contents
        assert "Not tagged" not in contents

    def test_find_by_entity(self, memory_repo):
        """Test finding memories by entity."""
        mem1 = Memory(content="John likes Python", memory_type="working")
        mem1.add_entity("John", "person")
        mem1.add_entity("Python", "language")

        mem2 = Memory(content="John works at Acme", memory_type="working")
        mem2.add_entity("John", "person")

        mem3 = Memory(content="Sarah likes Java", memory_type="working")
        mem3.add_entity("Sarah", "person")

        memory_repo.save(mem1)
        memory_repo.save(mem2)
        memory_repo.save(mem3)

        john_memories = memory_repo.find_by_entity("John")

        assert len(john_memories) == 2
        contents = [m.content for m in john_memories]
        assert "John likes Python" in contents
        assert "John works at Acme" in contents

    def test_update_memory(self, memory_repo):
        """Test updating an existing memory."""
        memory = Memory(content="Original", memory_type="working", importance=5)
        memory_repo.save(memory)

        # Update
        memory.content = "Updated content"
        memory.importance = 8
        memory.add_tag("updated")

        updated = memory_repo.update(memory)

        # Retrieve and verify
        retrieved = memory_repo.find_by_id(memory.id)
        assert retrieved.content == "Updated content"
        assert retrieved.importance == 8
        assert "updated" in retrieved.tags

    def test_delete_memory(self, memory_repo):
        """Test deleting a memory."""
        memory = Memory(content="To be deleted", memory_type="working")
        memory_repo.save(memory)

        # Verify it exists
        assert memory_repo.find_by_id(memory.id) is not None

        # Delete
        result = memory_repo.delete(memory.id)
        assert result is True

        # Verify it's gone
        assert memory_repo.find_by_id(memory.id) is None

        # Deleting non-existent returns False
        result = memory_repo.delete("nonexistent")
        assert result is False

    def test_link_memories(self, memory_repo):
        """Test creating links between memories."""
        source = Memory(content="Summary", memory_type="short_term")
        target = Memory(content="Detail", memory_type="working")

        memory_repo.save(source)
        memory_repo.save(target)

        # Create link
        memory_repo.link_memories(source.id, target.id, "summary_of")

        # Retrieve linked memories
        linked = memory_repo.get_linked_memories(source.id)

        assert len(linked) == 1
        assert linked[0].id == target.id

    def test_count_by_type(self, memory_repo):
        """Test counting memories by type."""
        memory_repo.save(Memory(content="W1", memory_type="working"))
        memory_repo.save(Memory(content="W2", memory_type="working"))
        memory_repo.save(Memory(content="ST1", memory_type="short_term"))
        memory_repo.save(Memory(content="LT1", memory_type="long_term"))

        assert memory_repo.count_by_type("working") == 2
        assert memory_repo.count_by_type("short_term") == 1
        assert memory_repo.count_by_type("long_term") == 1
        assert memory_repo.count_by_type("semantic") == 0

    def test_get_recent(self, memory_repo):
        """Test getting recent memories."""
        for i in range(5):
            memory_repo.save(Memory(content=f"Memory {i}", memory_type="working"))

        recent = memory_repo.get_recent(limit=3)

        assert len(recent) == 3
        # Should be in reverse chronological order (most recent first)
        assert recent[0].content == "Memory 4"

    def test_get_recent_by_type(self, memory_repo):
        """Test getting recent memories filtered by type."""
        memory_repo.save(Memory(content="W1", memory_type="working"))
        memory_repo.save(Memory(content="ST1", memory_type="short_term"))
        memory_repo.save(Memory(content="W2", memory_type="working"))

        recent_working = memory_repo.get_recent(limit=10, memory_type="working")

        assert len(recent_working) == 2
        assert all(m.memory_type == "working" for m in recent_working)
