"""Unit tests for EmotionalState value object."""

import pytest

from dmn.domain.value_objects.emotional_state import EmotionalState


class TestEmotionalState:
    """Test EmotionalState value object."""

    def test_create_with_defaults(self):
        """Test creating emotional state with default values."""
        state = EmotionalState()

        assert state.energy == 0.5
        assert state.valence == 0.5
        assert state.focus == 0.5

    def test_create_with_custom_values(self):
        """Test creating with custom values."""
        state = EmotionalState(energy=0.8, valence=0.7, focus=0.6)

        assert state.energy == 0.8
        assert state.valence == 0.7
        assert state.focus == 0.6

    def test_values_out_of_range_raise_error(self):
        """Test that values outside [0.0, 1.0] raise ValueError."""
        with pytest.raises(ValueError, match="must be between 0.0 and 1.0"):
            EmotionalState(energy=1.5)

        with pytest.raises(ValueError, match="must be between 0.0 and 1.0"):
            EmotionalState(valence=-0.1)

        with pytest.raises(ValueError, match="must be between 0.0 and 1.0"):
            EmotionalState(focus=2.0)

    def test_immutability(self):
        """Test that EmotionalState is immutable (frozen)."""
        state = EmotionalState(energy=0.5, valence=0.5, focus=0.5)

        with pytest.raises(AttributeError):
            state.energy = 0.8  # Should fail - frozen dataclass

    def test_update_method(self):
        """Test update method creates new instance."""
        state = EmotionalState(energy=0.5, valence=0.5, focus=0.5)

        new_state = state.update(energy=0.8)

        # Original unchanged
        assert state.energy == 0.5
        assert state.valence == 0.5
        assert state.focus == 0.5

        # New state has updated value
        assert new_state.energy == 0.8
        assert new_state.valence == 0.5  # Unchanged
        assert new_state.focus == 0.5  # Unchanged

    def test_update_multiple_values(self):
        """Test updating multiple values at once."""
        state = EmotionalState(energy=0.5, valence=0.5, focus=0.5)

        new_state = state.update(energy=0.8, focus=0.7)

        assert new_state.energy == 0.8
        assert new_state.valence == 0.5  # Unchanged
        assert new_state.focus == 0.7

    def test_apply_delta(self):
        """Test applying delta adjustments."""
        state = EmotionalState(energy=0.5, valence=0.5, focus=0.5)

        new_state = state.apply_delta(delta_energy=0.2, delta_valence=-0.1)

        assert new_state.energy == 0.7
        assert new_state.valence == 0.4
        assert new_state.focus == 0.5  # Unchanged

    def test_apply_delta_clamping(self):
        """Test that apply_delta clamps values to [0.0, 1.0]."""
        state = EmotionalState(energy=0.9, valence=0.1, focus=0.5)

        # Delta would exceed 1.0
        new_state = state.apply_delta(delta_energy=0.5)
        assert new_state.energy == 1.0  # Clamped

        # Delta would go below 0.0
        new_state = state.apply_delta(delta_valence=-0.5)
        assert new_state.valence == 0.0  # Clamped

    def test_repr(self):
        """Test string representation."""
        state = EmotionalState(energy=0.75, valence=0.60, focus=0.85)

        repr_str = repr(state)
        assert "0.75" in repr_str
        assert "0.60" in repr_str
        assert "0.85" in repr_str
        assert "EmotionalState" in repr_str
