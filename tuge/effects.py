"""Render-only effects: logical position and visibility are never mutated."""
import math
from dataclasses import dataclass
from .utils import number

@dataclass
class Effect:
    """Render-only effect state for ghost, shake, or flash visuals."""
    name: str
    duration: float | None = None
    strength: float = 5.0
    elapsed: float = 0.0

    def __post_init__(self):
        if self.name not in {"ghost", "shake", "flash"}:
            raise ValueError("effect must be 'ghost', 'shake' or 'flash'")
        if self.duration is not None:
            self.duration = number(self.duration, "duration", positive=True)
        self.strength = number(self.strength, "strength", minimum=0)

    def offset(self):
        """Return the current visual shake offset without changing game state."""
        return (math.sin(self.elapsed*97)*self.strength,
                math.sin(self.elapsed*131)*self.strength)
