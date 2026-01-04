"""SQLite implementation of StateRepository."""

from datetime import datetime
import sqlite3

from ....domain.entities.state import AgentState
from ....domain.value_objects.emotional_state import EmotionalState
from ....domain.repositories.state_repository import StateRepository


class SQLiteStateRepository(StateRepository):
    """
    SQLite adapter implementing StateRepository port.

    Handles agent state persistence using SQLite database.
    """

    def __init__(self, connection: sqlite3.Connection):
        """Initialize repository with database connection."""
        self.conn = connection

    def save(self, state: AgentState) -> AgentState:
        """Persist agent state to storage."""
        state.updated_at = datetime.now()

        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE agent_state
            SET energy = ?,
                valence = ?,
                focus = ?,
                last_meso_loop = ?,
                last_macro_loop = ?,
                meso_loop_count = ?,
                macro_loop_count = ?,
                conversation_count = ?,
                total_memories = ?,
                updated_at = ?
            WHERE id = 1
        """, (
            state.emotional_state.energy,
            state.emotional_state.valence,
            state.emotional_state.focus,
            state.last_meso_loop,
            state.last_macro_loop,
            state.meso_loop_count,
            state.macro_loop_count,
            state.conversation_count,
            state.total_memories,
            state.updated_at
        ))

        self.conn.commit()
        return state

    def load(self) -> AgentState:
        """Load current agent state."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT energy, valence, focus,
                   last_meso_loop, last_macro_loop,
                   meso_loop_count, macro_loop_count,
                   conversation_count, total_memories, updated_at
            FROM agent_state
            WHERE id = 1
        """)

        row = cursor.fetchone()
        if not row:
            # Initialize default state if none exists
            return self.initialize_default()

        return AgentState(
            id=1,
            emotional_state=EmotionalState(
                energy=row[0],
                valence=row[1],
                focus=row[2]
            ),
            last_meso_loop=row[3],
            last_macro_loop=row[4],
            meso_loop_count=row[5],
            macro_loop_count=row[6],
            conversation_count=row[7],
            total_memories=row[8],
            updated_at=row[9] if isinstance(row[9], datetime) else datetime.fromisoformat(row[9])
        )

    def initialize_default(self) -> AgentState:
        """Create and save default initial state."""
        state = AgentState()
        return self.save(state)

    def exists(self) -> bool:
        """Check if state exists in storage."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM agent_state WHERE id = 1")
        return cursor.fetchone()[0] > 0
