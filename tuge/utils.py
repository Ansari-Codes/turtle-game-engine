"""Validation and geometry helpers shared by engine components."""
import math

def number(value, name, minimum=None, positive=False):
    """Return ``value`` as a finite float after applying numeric constraints."""
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a finite number")
    value = float(value)
    if not math.isfinite(value) or (minimum is not None and value < minimum) or (positive and value <= 0):
        raise ValueError(f"Invalid {name}: {value}")
    return value

def direction(x1, y1, x2, y2):
    """Return the heading in degrees from one point to another."""
    return math.degrees(math.atan2(y2-y1, x2-x1)) % 360

