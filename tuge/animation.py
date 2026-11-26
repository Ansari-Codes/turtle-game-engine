"""Time-based frame playback independent of rendering."""
from .utils import number

class Animation:
    """Track the current frame in a looping or one-shot texture sequence."""

    def __init__(self, frames, interval=None, loop=True):
        """Create an animation from textures or ``(texture, duration)`` pairs."""
        frames = list(frames)
        if not frames:
            raise ValueError("animation needs at least one frame")
        self.frames = []
        for frame in frames:
            texture, duration = frame if isinstance(frame, (tuple, list)) else (frame, 0.1)
            duration = number(interval if interval is not None else duration,
                              "frame interval", positive=True)
            self.frames.append((texture, duration))
        self.loop = bool(loop)
        self.elapsed = 0.0
        self.paused = False
        self.finished = False
        self.index = 0
        self.duration = sum(t for _, t in self.frames)

    def tick(self, dt):
        """Advance by ``dt`` seconds and return the active texture."""
        if self.paused or self.finished:
            return self.frames[self.index][0]
        self.elapsed += dt
        if self.loop:
            self.elapsed %= self.duration
        elif self.elapsed >= self.duration:
            self.finished = True
            self.index = len(self.frames)-1
            return self.frames[-1][0]
        remaining = self.elapsed
        for i, (_, seconds) in enumerate(self.frames):
            if remaining + 1e-12 < seconds:
                self.index = i
                break
            remaining -= seconds
        return self.frames[self.index][0]

