"""Session entity - Represents a conversation session."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
import uuid


@dataclass
class Session:
    """
    Session entity representing a conversation session.

    A session groups related conversation turns and memories together.
    """

    id: str = field(default_factory=lambda: f"sess_{uuid.uuid4().hex[:12]}")
    started_at: datetime = field(default_factory=datetime.now)
    ended_at: Optional[datetime] = None
    message_count: int = 0
    title: Optional[str] = None
    emotional_summary: Optional[str] = None

    def is_active(self) -> bool:
        """Check if this session is currently active."""
        return self.ended_at is None

    def end_session(self) -> None:
        """Mark this session as ended."""
        if self.ended_at is None:
            self.ended_at = datetime.now()

    def increment_message_count(self) -> None:
        """Increment the message counter."""
        self.message_count += 1

    def set_title(self, title: str) -> None:
        """Set or update the session title."""
        self.title = title

    def set_emotional_summary(self, summary: str) -> None:
        """Set the emotional summary (typically from meso-loop reflection)."""
        self.emotional_summary = summary

    def duration_seconds(self) -> Optional[float]:
        """
        Calculate session duration in seconds.

        Returns None if session is still active.
        """
        if self.ended_at is None:
            return None
        return (self.ended_at - self.started_at).total_seconds()

    def __repr__(self) -> str:
        """String representation for debugging."""
        status = "active" if self.is_active() else "ended"
        return (
            f"Session(id='{self.id}', status='{status}', "
            f"messages={self.message_count}, title='{self.title}')"
        )
