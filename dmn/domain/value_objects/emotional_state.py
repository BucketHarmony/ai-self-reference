"""EmotionalState value object - Represents agent's emotional state."""

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class EmotionalState:
    """
    Value object representing the agent's emotional state.

    All values are in range [0.0, 1.0]:
    - energy: 0.0 (exhausted) to 1.0 (energized)
    - valence: 0.0 (negative) to 1.0 (positive)
    - focus: 0.0 (diffuse) to 1.0 (concentrated)

    Immutable (frozen=True) to ensure value object semantics.
    """

    energy: float = 0.5
    valence: float = 0.5
    focus: float = 0.5

    def __post_init__(self):
        """Validate emotional state values."""
        self._validate_range("energy", self.energy)
        self._validate_range("valence", self.valence)
        self._validate_range("focus", self.focus)

    def _validate_range(self, name: str, value: float):
        """Ensure value is in valid range [0.0, 1.0]."""
        if not isinstance(value, (int, float)):
            raise ValueError(f"{name} must be a number")
        if not 0.0 <= value <= 1.0:
            raise ValueError(
                f"{name} must be between 0.0 and 1.0, got {value}"
            )

    def update(
        self,
        energy: Optional[float] = None,
        valence: Optional[float] = None,
        focus: Optional[float] = None
    ) -> "EmotionalState":
        """
        Create a new EmotionalState with updated values.

        Since this is a value object (immutable), returns a new instance.
        """
        return EmotionalState(
            energy=energy if energy is not None else self.energy,
            valence=valence if valence is not None else self.valence,
            focus=focus if focus is not None else self.focus,
        )

    def apply_delta(
        self,
        delta_energy: float = 0.0,
        delta_valence: float = 0.0,
        delta_focus: float = 0.0
    ) -> "EmotionalState":
        """
        Create a new EmotionalState with delta adjustments applied.

        Values are clamped to [0.0, 1.0] range.
        """
        return EmotionalState(
            energy=max(0.0, min(1.0, self.energy + delta_energy)),
            valence=max(0.0, min(1.0, self.valence + delta_valence)),
            focus=max(0.0, min(1.0, self.focus + delta_focus)),
        )

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"EmotionalState(energy={self.energy:.2f}, "
            f"valence={self.valence:.2f}, focus={self.focus:.2f})"
        )
