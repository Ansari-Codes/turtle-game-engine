"""Window lifecycle, input routing, rendering and asset caching."""
from pathlib import Path
import time
import sys
from PIL import Image, ImageDraw, ImageColor
from . import event
from .events import EventEmitter
from .scheduler import Scheduled, Scheduler
from .utils import number

class Window(EventEmitter, Scheduled):
    """Own a game canvas, its sprites, input state, and update loop.

    Coordinates use a centered Cartesian system: ``(0, 0)`` is the middle of
    the window, positive X points right, and positive Y points up.  A normal
    window renders through Tk/Turtle; a headless window can be advanced with
    :meth:`step` for tests.
    """

    def __init__(self, width=800, height=600, title="TUGE", background=None,
                 fps=60, *, headless=False, visible=True, resizable=False):
        """Create a window and optionally create its Tk interface.

        Args:
            width: Canvas width in pixels.
            height: Canvas height in pixels.
            title: Native window title.
            background: A color or image path, or ``None`` for the default.
            fps: Target update frequency for the native event loop.
            headless: Skip Tk creation and require manual :meth:`step` calls.
            visible: Create a native window without showing it immediately.
            resizable: Allow the user to resize the native window.
        """
        super().__init__()
        self._width = int(number(width, "width", positive=True))
        self._height = int(number(height, "height", positive=True))
        if min(self._width, self._height) < 1:
            raise ValueError("window dimensions must be at least 1")
        self.fps = fps
        self._title = str(title)
        self._headless = headless
        self._resizable = bool(resizable)
        self._sprites = []
        self._textures = {}
        self._scheduler = Scheduler()
        self._running = self._closed = self._paused = self._started = False
        self._stepping = False
        self._root = self._screen = self._canvas = None
        self._timer = None
        self._keys = set()
        self._mouse = (0.0, 0.0)
        self._mouse_buttons = set()
        self._hover = None
        self._pressed = {}
        self._serial = 0
        if not headless:
            self._create_ui(visible)
        if background is not None:
            self.set_background(background)

    @property
    def width(self):
        return self._width

    @property
    def height(self):
        return self._height

    @property
    def title(self):
        return self._title

    @title.setter
    def title(self, value):
        self._title = str(value)
        if self._root is not None and not self._closed:
            self._root.title(self._title)

    @property
    def fps(self):
        return self._fps

    @fps.setter
    def fps(self, value):
        self._fps = number(value, "fps", positive=True)

    def _check_alive(self):
        if self._closed:
            raise RuntimeError("Window is closed")

    def _create_ui(self, visible):
        import tkinter as tk
        import turtle
        self._root = tk.Tk()
        self._root.withdraw()
        self._root.title(self.title)
        self._root.resizable(self._resizable, self._resizable)
        self._canvas = tk.Canvas(self._root, width=self.width, height=self.height,
                                 highlightthickness=0, borderwidth=0)
        self._canvas.pack(fill="both" if self._resizable else "none",
                          expand=self._resizable)
        if self._resizable:
            self._canvas.bind("<Configure>", self._on_resize)
        self._screen = turtle.TurtleScreen(self._canvas)
        self._screen.tracer(0, 0)
        self._screen.bgcolor("#152238")
        self._canvas.configure(scrollregion=(-self.width/2, -self.height/2,
                                             self.width/2, self.height/2))
        self._root.protocol("WM_DELETE_WINDOW", self.close)
        self._root.bind("<KeyPress>", lambda e: self._key(event.KEY_DOWN, e.keysym))
        self._root.bind("<KeyRelease>", lambda e: self._key(event.KEY_UP, e.keysym))
        self._root.bind("<FocusOut>", lambda e: self._release_keys())
        self._canvas.bind("<Motion>", lambda e: self._tk_mouse(event.MOUSE_MOVE, e))
        self._canvas.bind("<Enter>", lambda e: self._tk_mouse(event.MOUSE_ENTER, e))
        self._canvas.bind("<Leave>", lambda e: self._tk_mouse(event.MOUSE_LEAVE, e))
        for button in (1, 2, 3):
            self._canvas.bind(f"<ButtonPress-{button}>",
                lambda e, b=button: self._tk_mouse(event.MOUSE_DOWN, e, b))
            self._canvas.bind(f"<ButtonRelease-{button}>",
                lambda e, b=button: self._tk_mouse(event.MOUSE_UP, e, b))
        self._root.update_idletasks()
        if visible:
            self._root.deiconify()
            self._canvas.focus_set()

    def _on_resize(self, e):
        if e.width < 1 or e.height < 1:
            return
        self._width, self._height = e.width, e.height
        if self._canvas is not None:
            self._canvas.configure(scrollregion=(-e.width/2, -e.height/2,
                                                 e.width/2, e.height/2))

    def set_background(self, background):
        """Set a Tk color, hex color, or a background image path."""
        self._check_alive()
        value = str(background)
        if Path(value).is_file():
            image = self._load_texture(value).resize((self.width, self.height))
            if not self._headless:
                from PIL import ImageTk
                self._background_photo = ImageTk.PhotoImage(image, master=self._root)
                self._canvas.delete("tuge-background")
                self._canvas.create_image(0, 0, image=self._background_photo,
                                          tags="tuge-background")
                self._canvas.tag_lower("tuge-background")
        elif not self._headless:
            self._screen.bgcolor(value)
            self._canvas.delete("tuge-background")
        else:
            ImageColor.getrgb(value)

    def _load_texture(self, texture):
        key = str(Path(texture).expanduser().resolve())
        if key not in self._textures:
            with Image.open(key) as source:
                self._textures[key] = source.convert("RGBA")
        return self._textures[key]

    def _image(self, texture, color):
        builtins = {None, "square", "circle", "triangle", "arrow", "classic", "turtle"}
        if texture not in builtins:
            return self._load_texture(texture)
        key = (texture, color)
        if key not in self._textures:
            image = Image.new("RGBA", (100, 100))
            draw = ImageDraw.Draw(image)
            if texture == "circle":
                draw.ellipse((1, 1, 99, 99), fill=color)
            elif texture in {"triangle", "arrow", "classic"}:
                draw.polygon([(99, 50), (1, 1), (22, 50), (1, 99)], fill=color)
            elif texture == "turtle":
                draw.ellipse((15, 18, 78, 82), fill=color)
                for box in [(72,35,99,65),(18,0,39,29),(18,71,39,99),(60,0,80,29),(60,71,80,99)]:
                    draw.ellipse(box, fill=color)
            else:
                draw.rectangle((0, 0, 99, 99), fill=color)
            self._textures[key] = image
        return self._textures[key]

    def add(self, sprite):
        """Add an existing sprite belonging to this window."""
        self._check_alive()
        if sprite.window is not self:
            raise ValueError("Sprite belongs to a different Window")
        if sprite._removed:
            raise ValueError("Removed sprites cannot be re-added; create a new Sprite")
        if sprite not in self._sprites:
            self._sprites.append(sprite)
        return sprite

    def remove(self, sprite):
        """Remove and dispose a sprite, including its tasks and listeners."""
        if sprite not in self._sprites:
            return
        self._sprites.remove(sprite)
        self._scheduler.remove_owner(sprite)
        sprite._dispose()
        if self._hover is sprite:
            self._hover = None
        self._pressed = {b: s for b, s in self._pressed.items() if s is not sprite}

    def clear(self):
        """Remove every sprite currently owned by the window."""
        for sprite in tuple(self._sprites):
            self.remove(sprite)

    def pause(self):
        """Freeze game-time updates, timers, animations, and effects."""
        self._paused = True

    def resume(self):
        """Resume game-time updates and reset the real-time clock baseline."""
        self._paused = False
        self._last_time = time.perf_counter()

    def step(self, dt):
        """Advance one frame manually by ``dt`` seconds.

        This method emits ``START`` once, advances timers, emits ``UPDATE``,
        updates sprites, and renders when a native window is present.
        """
        self._check_alive()
        dt = number(dt, "dt", minimum=0)
        if self._stepping:
            raise RuntimeError("step() cannot be called recursively")
        self._stepping = True
        try:
            if not self._started:
                self._started = True
                self._emit(event.START)
            if self._closed:
                return
            if not self._paused:
                self._scheduler.tick(dt)
                if self._closed:
                    return
                self._emit(event.UPDATE, dt=dt)
                if self._closed:
                    return
                for sprite in tuple(self._sprites):
                    if not sprite._removed:
                        sprite._update(dt)
            if not self._closed:
                self._render()
        finally:
            self._stepping = False

    def _render(self):
        if self._headless:
            return
        for sprite in sorted(self._sprites, key=lambda s: (s.z, s._order)):
            sprite._render()
            self._canvas.tag_raise(sprite._turtle.turtle._item)
        self._screen.update()

    def _tick(self):
        if not self._running or self._closed:
            return
        start = time.perf_counter()
        dt = start-self._last_time
        self._last_time = start
        self._timer = None
        try:
            self.step(dt)
        except Exception:
            info = sys.exc_info()
            try:
                self.close()
            finally:
                import traceback
                traceback.print_exception(*info)
            return
        if not self._closed:
            delay = max(1, round((1/self.fps-(time.perf_counter()-start))*1000))
            self._timer = self._root.after(delay, self._tick)

    def run(self):
        """Start the native Tk event loop; headless windows must use ``step``."""
        self._check_alive()
        if self._headless:
            raise RuntimeError("Use step(dt) with headless=True")
        if self._running:
            return
        self._running = True
        self._last_time = time.perf_counter()
        self._timer = self._root.after(0, self._tick)
        self._root.mainloop()

    def close(self):
        """Close the window and dispose its sprites, tasks, listeners, and UI."""
        if self._closed:
            return
        self._closed = True
        self._running = False
        try:
            self._emit(event.CLOSE)
        finally:
            for task in self._scheduler.tasks:
                task.cancel()
            self._scheduler.tasks.clear()
            self.clear()
            self._events.clear()
            self._textures.clear()
            if self._root is not None:
                import turtle
                if self._timer is not None:
                    self._root.after_cancel(self._timer)
                if self._screen in turtle.RawTurtle.screens:
                    turtle.RawTurtle.screens.remove(self._screen)
                self._root.destroy()

    def key_pressed(self, key):
        """Return whether a normalized keyboard key is currently held."""
        return key.lower() in self._keys

    def mouse_position(self):
        """Return the latest mouse position in centered game coordinates."""
        return self._mouse

    def mouse_down(self, button=1):
        """Return whether a mouse button is currently held down."""
        return button in self._mouse_buttons

    def _key(self, kind, key):
        if self._closed:
            return
        key = key.lower()
        if kind == event.KEY_DOWN:
            if key in self._keys:
                return
            self._keys.add(key)
        else:
            self._keys.discard(key)
        self._emit(kind, key=key)

    def _release_keys(self):
        for key in tuple(self._keys):
            self._key(event.KEY_UP, key)
        self._mouse_buttons.clear()
        self._pressed.clear()

    def _tk_mouse(self, kind, e, button=None):
        if self._closed:
            return
        self._mouse_event(kind, self._canvas.canvasx(e.x),
                          -self._canvas.canvasy(e.y), button)

    def _hit(self, x, y):
        for sprite in sorted(self._sprites, key=lambda s: (s.z, s._order), reverse=True):
            if sprite.visible and sprite._contains(x, y):
                return sprite
        return None

    def _mouse_event(self, kind, x, y, button=None):
        self._mouse = (x, y)
        data = dict(x=x, y=y, button=button)
        hit = None if kind == event.MOUSE_LEAVE else self._hit(x, y)
        if hit is not self._hover:
            previous, self._hover = self._hover, hit
            if previous is not None and not previous._removed:
                previous._emit(event.MOUSE_LEAVE, **data)
            if hit is not None and not hit._removed:
                hit._emit(event.MOUSE_ENTER, **data)
        if self._closed:
            return
        if kind == event.MOUSE_DOWN:
            self._mouse_buttons.add(button)
            self._pressed[button] = hit
        elif kind == event.MOUSE_UP:
            self._mouse_buttons.discard(button)
        self._emit(kind, **data)
        if self._closed:
            return
        if hit is not None and not hit._removed and kind not in {event.MOUSE_ENTER, event.MOUSE_LEAVE}:
            hit._emit(kind, **data)
        if kind == event.MOUSE_UP:
            pressed = self._pressed.pop(button, False)
            if pressed is hit and hit is not None and not hit._removed:
                hit._emit(event.CLICK, **data)
            if pressed is not False and not self._closed:
                self._emit(event.CLICK, **data)
    
    def play_sound(self, path):
        """Play a WAV asynchronously on Windows; other platforms raise an error."""
        self._check_alive()
        path = Path(path).resolve()
        if not path.is_file():
            raise FileNotFoundError(path)
        if path.suffix.lower() != ".wav":
            raise ValueError("v0.1 audio supports WAV files only")
        if sys.platform != "win32":
            raise NotImplementedError("v0.1 WAV playback requires Windows")
        import winsound
        winsound.PlaySound(str(path), winsound.SND_FILENAME | winsound.SND_ASYNC)
