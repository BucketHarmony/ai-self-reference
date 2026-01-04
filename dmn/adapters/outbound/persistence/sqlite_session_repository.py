"""SQLite implementation of SessionRepository."""

from datetime import datetime
from typing import List, Optional
import sqlite3

from ....domain.entities.session import Session
from ....domain.repositories.session_repository import SessionRepository


class SQLiteSessionRepository(SessionRepository):
    """
    SQLite adapter implementing SessionRepository port.

    Handles session persistence using SQLite database.
    """

    def __init__(self, connection: sqlite3.Connection):
        """Initialize repository with database connection."""
        self.conn = connection

    def save(self, session: Session) -> Session:
        """Persist a session to storage."""
        cursor = self.conn.cursor()

        cursor.execute("""
            INSERT OR REPLACE INTO sessions (
                id, started_at, ended_at, message_count, title, emotional_summary
            ) VALUES (?, ?, ?, ?, ?, ?)
        """, (
            session.id,
            session.started_at,
            session.ended_at,
            session.message_count,
            session.title,
            session.emotional_summary
        ))

        self.conn.commit()
        return session

    def find_by_id(self, session_id: str) -> Optional[Session]:
        """Retrieve session by ID."""
        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT id, started_at, ended_at, message_count, title, emotional_summary
            FROM sessions
            WHERE id = ?
        """, (session_id,))

        row = cursor.fetchone()
        if not row:
            return None

        return self._row_to_session(row)

    def find_active(self) -> Optional[Session]:
        """Find currently active session (ended_at is NULL)."""
        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT id, started_at, ended_at, message_count, title, emotional_summary
            FROM sessions
            WHERE ended_at IS NULL
            ORDER BY started_at DESC
            LIMIT 1
        """)

        row = cursor.fetchone()
        if not row:
            return None

        return self._row_to_session(row)

    def get_all(self, limit: Optional[int] = None) -> List[Session]:
        """Get all sessions."""
        cursor = self.conn.cursor()

        if limit:
            cursor.execute("""
                SELECT id, started_at, ended_at, message_count, title, emotional_summary
                FROM sessions
                ORDER BY started_at DESC
                LIMIT ?
            """, (limit,))
        else:
            cursor.execute("""
                SELECT id, started_at, ended_at, message_count, title, emotional_summary
                FROM sessions
                ORDER BY started_at DESC
            """)

        return [self._row_to_session(row) for row in cursor.fetchall()]

    def update(self, session: Session) -> Session:
        """Update existing session."""
        cursor = self.conn.cursor()

        cursor.execute("""
            UPDATE sessions
            SET ended_at = ?,
                message_count = ?,
                title = ?,
                emotional_summary = ?
            WHERE id = ?
        """, (
            session.ended_at,
            session.message_count,
            session.title,
            session.emotional_summary,
            session.id
        ))

        self.conn.commit()
        return session

    def end_session(self, session_id: str) -> bool:
        """Mark a session as ended."""
        cursor = self.conn.cursor()

        cursor.execute("""
            UPDATE sessions
            SET ended_at = ?
            WHERE id = ? AND ended_at IS NULL
        """, (datetime.now(), session_id))

        self.conn.commit()
        return cursor.rowcount > 0

    def delete(self, session_id: str) -> bool:
        """Delete session by ID."""
        cursor = self.conn.cursor()

        cursor.execute("DELETE FROM sessions WHERE id = ?", (session_id,))

        self.conn.commit()
        return cursor.rowcount > 0

    def _row_to_session(self, row) -> Session:
        """Convert database row to Session entity."""
        return Session(
            id=row[0],
            started_at=row[1] if isinstance(row[1], datetime) else datetime.fromisoformat(row[1]),
            ended_at=row[2] if row[2] is None or isinstance(row[2], datetime) else datetime.fromisoformat(row[2]),
            message_count=row[3],
            title=row[4],
            emotional_summary=row[5]
        )
