"""Memory entity - Core domain model for DMN memories."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional
import uuid


@dataclass
class Memory:
    """
    Memory entity representing a stored memory in the DMN system.

    Follows Clean Architecture principles - pure domain logic with no
    external dependencies.
    """

    content: str
    memory_type: str  # 'working', 'short_term', 'long_term', 'semantic'
    id: str = field(default_factory=lambda: f"mem_{uuid.uuid4().hex[:12]}")
    summary: Optional[str] = None
    importance: int = 5
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    source: Optional[str] = None
    session_id: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    entities: List[tuple[str, str]] = field(default_factory=list)  # (name, type)

    def __post_init__(self):
        """Validate memory after initialization."""
        self._validate_memory_type()
        self._validate_importance()
        self._validate_content()

    def _validate_memory_type(self):
        """Ensure memory type is valid."""
        valid_types = {'working', 'short_term', 'long_term', 'semantic'}
        if self.memory_type not in valid_types:
            raise ValueError(
                f"Invalid memory_type '{self.memory_type}'. "
                f"Must be one of {valid_types}"
            )

    def _validate_importance(self):
        """Ensure importance is in valid range [0-10]."""
        if not isinstance(self.importance, int):
            raise ValueError("Importance must be an integer")
        if not 0 <= self.importance <= 10:
            raise ValueError(
                f"Importance must be between 0 and 10, got {self.importance}"
            )

    def _validate_content(self):
        """Ensure content is not empty."""
        if not self.content or not self.content.strip():
            raise ValueError("Memory content cannot be empty")

    def add_tag(self, tag: str) -> None:
        """Add a tag to this memory if not already present."""
        if tag and tag not in self.tags:
            self.tags.append(tag)
            self.updated_at = datetime.now()

    def remove_tag(self, tag: str) -> bool:
        """Remove a tag from this memory. Returns True if removed."""
        if tag in self.tags:
            self.tags.remove(tag)
            self.updated_at = datetime.now()
            return True
        return False

    def add_entity(self, entity_name: str, entity_type: str) -> None:
        """Add an entity to this memory if not already present."""
        entity_tuple = (entity_name, entity_type)
        if entity_tuple not in self.entities:
            self.entities.append(entity_tuple)
            self.updated_at = datetime.now()

    def update_summary(self, summary: str) -> None:
        """Update the summary for this memory."""
        self.summary = summary
        self.updated_at = datetime.now()

    def update_importance(self, importance: int) -> None:
        """Update importance level with validation."""
        if not 0 <= importance <= 10:
            raise ValueError(f"Importance must be between 0 and 10, got {importance}")
        self.importance = importance
        self.updated_at = datetime.now()

    def is_working_memory(self) -> bool:
        """Check if this is a working memory."""
        return self.memory_type == 'working'

    def is_short_term(self) -> bool:
        """Check if this is a short-term memory."""
        return self.memory_type == 'short_term'

    def is_long_term(self) -> bool:
        """Check if this is a long-term memory."""
        return self.memory_type == 'long_term'

    def is_semantic(self) -> bool:
        """Check if this is a semantic memory."""
        return self.memory_type == 'semantic'

    def __repr__(self) -> str:
        """String representation for debugging."""
        content_preview = self.content[:50] + "..." if len(self.content) > 50 else self.content
        return (
            f"Memory(id='{self.id}', type='{self.memory_type}', "
            f"importance={self.importance}, content='{content_preview}')"
        )
