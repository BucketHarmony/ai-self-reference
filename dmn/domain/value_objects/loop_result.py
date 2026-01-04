"""LoopResult value object - Represents the result of a loop execution."""

from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional


@dataclass(frozen=True)
class LoopResult:
    """
    Value object representing the result of a loop execution (meso or macro).

    Immutable to ensure value object semantics.
    """

    loop_type: str  # 'meso' or 'macro'
    executed_at: datetime
    success: bool
    summary: Optional[str] = None
    insights: List[str] = None
    tags: List[str] = None
    error_message: Optional[str] = None
    memories_processed: int = 0
    memories_created: int = 0
    tokens_used: int = 0

    def __post_init__(self):
        """Validate loop result after initialization."""
        # Handle mutable default arguments
        if self.insights is None:
            object.__setattr__(self, 'insights', [])
        if self.tags is None:
            object.__setattr__(self, 'tags', [])

        # Validate loop type
        if self.loop_type not in ('meso', 'macro', 'main'):
            raise ValueError(
                f"Invalid loop_type '{self.loop_type}'. Must be 'meso', 'macro', or 'main'"
            )

        # Validate counts
        if self.memories_processed < 0:
            raise ValueError("memories_processed cannot be negative")
        if self.memories_created < 0:
            raise ValueError("memories_created cannot be negative")
        if self.tokens_used < 0:
            raise ValueError("tokens_used cannot be negative")

    def is_meso_loop(self) -> bool:
        """Check if this is a meso-loop result."""
        return self.loop_type == 'meso'

    def is_macro_loop(self) -> bool:
        """Check if this is a macro-loop result."""
        return self.loop_type == 'macro'

    def is_main_loop(self) -> bool:
        """Check if this is a main-loop result."""
        return self.loop_type == 'main'

    def __repr__(self) -> str:
        """String representation."""
        status = "SUCCESS" if self.success else "FAILED"
        return (
            f"LoopResult({self.loop_type}, {status}, "
            f"processed={self.memories_processed}, created={self.memories_created})"
        )
