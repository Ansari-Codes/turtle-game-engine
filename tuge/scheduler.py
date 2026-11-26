"""Game-time scheduling. Paused windows do not advance these timers."""
from dataclasses import dataclass
from .utils import number

@dataclass(eq=False)
class Task:
    """Handle for a scheduled callback; cancelling it makes it inactive."""
    owner: object
    callback: object
    name: str | None
    interval: float
    remaining: float
    repeat: bool = False
    per_frame: bool = False
    active: bool = True

    def cancel(self):
        """Prevent this task from running again."""
        self.active = False

class Scheduler:
    """Internal owner-aware scheduler shared by a window and its sprites."""
    def __init__(self):
        self.tasks = []

    def add(self, owner, seconds, callback, name=None, repeat=False, per_frame=False):
        """Register a one-shot, repeating, or per-frame callback."""
        seconds = number(seconds, "seconds", minimum=0, positive=repeat)
        if not callable(callback):
            raise TypeError("callback must be callable")
        if name is not None:
            if not isinstance(name, str) or not name:
                raise ValueError("task name must be a non-empty string")
            self.stop(owner, name)
        task = Task(owner, callback, name, seconds, seconds, repeat, per_frame)
        self.tasks.append(task)
        return task

    def stop(self, owner, name):
        """Cancel a task by its owner and name, or by task handle."""
        for task in self.tasks:
            if task.owner is owner and (task is name or task.name == name):
                task.cancel()

    def remove_owner(self, owner):
        """Cancel and discard every task belonging to ``owner``."""
        for task in self.tasks:
            if task.owner is owner:
                task.cancel()
        self.tasks[:] = [t for t in self.tasks if t.active]

    def tick(self, dt):
        """Advance active tasks by ``dt`` seconds."""
        # Snapshot means newly scheduled work starts on the next frame.
        for task in tuple(self.tasks):
            if not task.active:
                continue
            if task.per_frame:
                task.callback(dt)
                continue
            task.remaining -= dt
            if task.remaining <= 1e-12:
                if task.repeat:
                    # Coalesce missed intervals instead of flooding callbacks.
                    task.remaining = task.interval - ((-task.remaining) % task.interval)
                else:
                    task.cancel()
                task.callback()
        self.tasks[:] = [t for t in self.tasks if t.active]

class Scheduled:
    """Mixin exposing the public timer methods used by windows and sprites."""
    def _schedule(self, seconds, callback, name=None, **options):
        self._check_alive()
        return self._scheduler.add(self, seconds, callback, name, **options)

    def after(self, seconds, callback, name=None):
        """Run ``callback()`` once after ``seconds`` of game time."""
        return self._schedule(seconds, callback, name)

    def every(self, seconds, callback, name=None):
        """Run ``callback()`` repeatedly at the given interval."""
        return self._schedule(seconds, callback, name, repeat=True)

    def forever(self, callback, name=None):
        """Run callback(dt) each unpaused frame; dt is in seconds."""
        return self._schedule(0, callback, name, per_frame=True)

    def stop(self, name):
        """Cancel a named task or returned task handle owned by this object."""
        self._scheduler.stop(self, name)

