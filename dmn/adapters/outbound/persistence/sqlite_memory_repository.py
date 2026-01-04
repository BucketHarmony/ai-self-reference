"""SQLite implementation of MemoryRepository."""

from datetime import datetime
from typing import List, Optional
import sqlite3

from ....domain.entities.memory import Memory
from ....domain.repositories.memory_repository import MemoryRepository


class SQLiteMemoryRepository(MemoryRepository):
    """
    SQLite adapter implementing MemoryRepository port.

    Handles all memory persistence operations using SQLite database.
    """

    def __init__(self, connection: sqlite3.Connection):
        """
        Initialize repository with database connection.

        Args:
            connection: Active SQLite connection
        """
        self.conn = connection

    def save(self, memory: Memory) -> Memory:
        """Persist a memory to storage."""
        cursor = self.conn.cursor()

        # Insert memory
        cursor.execute("""
            INSERT INTO memories (
                id, content, summary, memory_type, importance,
                created_at, updated_at, source, session_id
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            memory.id,
            memory.content,
            memory.summary,
            memory.memory_type,
            memory.importance,
            memory.created_at,
            memory.updated_at,
            memory.source,
            memory.session_id
        ))

        # Insert tags
        for tag in memory.tags:
            cursor.execute("""
                INSERT OR IGNORE INTO memory_tags (memory_id, tag)
                VALUES (?, ?)
            """, (memory.id, tag))

        # Insert entities
        for entity_name, entity_type in memory.entities:
            cursor.execute("""
                INSERT OR IGNORE INTO memory_entities (memory_id, entity_name, entity_type)
                VALUES (?, ?, ?)
            """, (memory.id, entity_name, entity_type))

        self.conn.commit()
        return memory

    def find_by_id(self, memory_id: str) -> Optional[Memory]:
        """Retrieve memory by ID."""
        cursor = self.conn.cursor()

        # Get memory
        cursor.execute("""
            SELECT id, content, summary, memory_type, importance,
                   created_at, updated_at, source, session_id
            FROM memories
            WHERE id = ?
        """, (memory_id,))

        row = cursor.fetchone()
        if not row:
            return None

        # Get tags
        cursor.execute("""
            SELECT tag FROM memory_tags WHERE memory_id = ?
        """, (memory_id,))
        tags = [row[0] for row in cursor.fetchall()]

        # Get entities
        cursor.execute("""
            SELECT entity_name, entity_type FROM memory_entities WHERE memory_id = ?
        """, (memory_id,))
        entities = [(row[0], row[1]) for row in cursor.fetchall()]

        return self._row_to_memory(row, tags, entities)

    def find_by_timeframe(
        self,
        start: datetime,
        end: datetime,
        memory_type: Optional[str] = None
    ) -> List[Memory]:
        """Retrieve memories within time range."""
        cursor = self.conn.cursor()

        if memory_type:
            cursor.execute("""
                SELECT id, content, summary, memory_type, importance,
                       created_at, updated_at, source, session_id
                FROM memories
                WHERE created_at BETWEEN ? AND ?
                  AND memory_type = ?
                ORDER BY created_at DESC
            """, (start, end, memory_type))
        else:
            cursor.execute("""
                SELECT id, content, summary, memory_type, importance,
                       created_at, updated_at, source, session_id
                FROM memories
                WHERE created_at BETWEEN ? AND ?
                ORDER BY created_at DESC
            """, (start, end))

        return self._rows_to_memories(cursor.fetchall())

    def find_by_tag(self, tag: str) -> List[Memory]:
        """Retrieve all memories with given tag."""
        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT m.id, m.content, m.summary, m.memory_type, m.importance,
                   m.created_at, m.updated_at, m.source, m.session_id
            FROM memories m
            JOIN memory_tags mt ON m.id = mt.memory_id
            WHERE mt.tag = ?
            ORDER BY m.created_at DESC
        """, (tag,))

        return self._rows_to_memories(cursor.fetchall())

    def find_by_entity(self, entity_name: str) -> List[Memory]:
        """Retrieve memories mentioning entity."""
        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT m.id, m.content, m.summary, m.memory_type, m.importance,
                   m.created_at, m.updated_at, m.source, m.session_id
            FROM memories m
            JOIN memory_entities me ON m.id = me.memory_id
            WHERE me.entity_name = ?
            ORDER BY m.created_at DESC
        """, (entity_name,))

        return self._rows_to_memories(cursor.fetchall())

    def find_by_session(self, session_id: str) -> List[Memory]:
        """Retrieve all memories for a session."""
        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT id, content, summary, memory_type, importance,
                   created_at, updated_at, source, session_id
            FROM memories
            WHERE session_id = ?
            ORDER BY created_at ASC
        """, (session_id,))

        return self._rows_to_memories(cursor.fetchall())

    def update(self, memory: Memory) -> Memory:
        """Update existing memory."""
        cursor = self.conn.cursor()

        memory.updated_at = datetime.now()

        cursor.execute("""
            UPDATE memories
            SET content = ?, summary = ?, importance = ?, updated_at = ?
            WHERE id = ?
        """, (memory.content, memory.summary, memory.importance, memory.updated_at, memory.id))

        # Update tags (delete and re-insert)
        cursor.execute("DELETE FROM memory_tags WHERE memory_id = ?", (memory.id,))
        for tag in memory.tags:
            cursor.execute("""
                INSERT INTO memory_tags (memory_id, tag) VALUES (?, ?)
            """, (memory.id, tag))

        # Update entities (delete and re-insert)
        cursor.execute("DELETE FROM memory_entities WHERE memory_id = ?", (memory.id,))
        for entity_name, entity_type in memory.entities:
            cursor.execute("""
                INSERT INTO memory_entities (memory_id, entity_name, entity_type)
                VALUES (?, ?, ?)
            """, (memory.id, entity_name, entity_type))

        self.conn.commit()
        return memory

    def delete(self, memory_id: str) -> bool:
        """Delete memory by ID."""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM memories WHERE id = ?", (memory_id,))
        self.conn.commit()
        return cursor.rowcount > 0

    def link_memories(self, source_id: str, target_id: str, link_type: str) -> None:
        """Create relationship between memories."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT OR IGNORE INTO memory_links (source_memory_id, target_memory_id, link_type)
            VALUES (?, ?, ?)
        """, (source_id, target_id, link_type))
        self.conn.commit()

    def get_linked_memories(
        self,
        memory_id: str,
        link_type: Optional[str] = None
    ) -> List[Memory]:
        """Get memories linked to given memory."""
        cursor = self.conn.cursor()

        if link_type:
            cursor.execute("""
                SELECT m.id, m.content, m.summary, m.memory_type, m.importance,
                       m.created_at, m.updated_at, m.source, m.session_id
                FROM memories m
                JOIN memory_links ml ON m.id = ml.target_memory_id
                WHERE ml.source_memory_id = ? AND ml.link_type = ?
            """, (memory_id, link_type))
        else:
            cursor.execute("""
                SELECT m.id, m.content, m.summary, m.memory_type, m.importance,
                       m.created_at, m.updated_at, m.source, m.session_id
                FROM memories m
                JOIN memory_links ml ON m.id = ml.target_memory_id
                WHERE ml.source_memory_id = ?
            """, (memory_id,))

        return self._rows_to_memories(cursor.fetchall())

    def count_by_type(self, memory_type: str) -> int:
        """Count memories of a specific type."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT COUNT(*) FROM memories WHERE memory_type = ?
        """, (memory_type,))
        return cursor.fetchone()[0]

    def get_recent(self, limit: int, memory_type: Optional[str] = None) -> List[Memory]:
        """Get most recent memories."""
        cursor = self.conn.cursor()

        if memory_type:
            cursor.execute("""
                SELECT id, content, summary, memory_type, importance,
                       created_at, updated_at, source, session_id
                FROM memories
                WHERE memory_type = ?
                ORDER BY created_at DESC
                LIMIT ?
            """, (memory_type, limit))
        else:
            cursor.execute("""
                SELECT id, content, summary, memory_type, importance,
                       created_at, updated_at, source, session_id
                FROM memories
                ORDER BY created_at DESC
                LIMIT ?
            """, (limit,))

        return self._rows_to_memories(cursor.fetchall())

    def _row_to_memory(self, row, tags: List[str], entities: List[tuple]) -> Memory:
        """Convert database row to Memory entity."""
        return Memory(
            id=row[0],
            content=row[1],
            summary=row[2],
            memory_type=row[3],
            importance=row[4],
            created_at=row[5] if isinstance(row[5], datetime) else datetime.fromisoformat(row[5]),
            updated_at=row[6] if isinstance(row[6], datetime) else datetime.fromisoformat(row[6]),
            source=row[7],
            session_id=row[8],
            tags=tags,
            entities=entities
        )

    def _rows_to_memories(self, rows) -> List[Memory]:
        """Convert multiple rows to Memory entities."""
        memories = []
        for row in rows:
            memory_id = row[0]

            # Get tags
            cursor = self.conn.cursor()
            cursor.execute("SELECT tag FROM memory_tags WHERE memory_id = ?", (memory_id,))
            tags = [r[0] for r in cursor.fetchall()]

            # Get entities
            cursor.execute("""
                SELECT entity_name, entity_type FROM memory_entities WHERE memory_id = ?
            """, (memory_id,))
            entities = [(r[0], r[1]) for r in cursor.fetchall()]

            memories.append(self._row_to_memory(row, tags, entities))

        return memories
