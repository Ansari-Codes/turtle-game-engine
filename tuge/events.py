"""Event values and the synchronous listener dispatcher used by TUGE."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Event:
    """Immutable event delivered to a registered callback.

    ``x``, ``y`` and ``button`` are populated for mouse events, ``key`` for
    keyboard events, and ``dt`` for update events.  Unused fields are ``None``
    or ``0.0``.
    """
    type: str
    target: object
    x: float | None = None
    y: float | None = None
    button: int | None = None
    key: str | None = None
    dt: float = 0.0

class EventEmitter:
    """Mixin that provides ``on``, ``once`` and ``off`` listener methods."""

    def __init__(self):
        """Create an emitter with no registered listeners."""
        self._events = {}

    def on(self, event_type, callback):
        """Register ``callback(event)`` and return it for later ``off()``."""
        if not callable(callback):
            raise TypeError("callback must be callable")
        self._events.setdefault(event_type, []).append((callback, False))
        return callback

    def once(self, event_type, callback):
        """Register a listener that is removed after its first delivery."""
        self.on(event_type, callback)
        self._events[event_type][-1] = (callback, True)
        return callback

    def off(self, event_type, callback=None):
        """Remove one callback, or every listener for ``event_type``."""
        if callback is None:
            self._events.pop(event_type, None)
        else:
            self._events[event_type] = [entry for entry in self._events.get(event_type, [])
                                        if entry[0] != callback]

    def _emit(self, event_type, **data):
        e = Event(event_type, self, **data)
        for entry in tuple(self._events.get(event_type, ())):
            # A callback can remove another listener before its turn.
            if entry not in self._events.get(event_type, ()):
                continue
            callback, once = entry
            if once:
                self._events[event_type].remove(entry)
            callback(e)

