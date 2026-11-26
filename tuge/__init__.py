"""Public package interface for TUGE, a small Turtle/Tkinter game engine.

The package intentionally exposes a small surface: create a :class:`Window`,
add :class:`Sprite` or :class:`Text` objects, register events, and start the
loop with ``run()``.  ``Window(headless=True)`` and ``step()`` are available
for deterministic tests and simulations.
"""
from . import event
from .events import Event
from .window import Window
from .sprite import Sprite, Text

__version__ = "0.1.0"
__all__ = ["Window", "Sprite", "Text", "Event", "event"]
