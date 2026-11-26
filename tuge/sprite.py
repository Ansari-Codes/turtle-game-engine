"""High-level game objects composed around an internal RawTurtle."""
import math
from PIL import Image, ImageColor
from .events import EventEmitter
from .scheduler import Scheduled
from .animation import Animation
from .effects import Effect
from .utils import number, direction
from . import event

class Sprite(EventEmitter, Scheduled):
    """A drawable, interactive object managed by a :class:`~tuge.Window`.

    Sprites expose logical position, heading, size, visibility, texture, and
    color state.  They also receive mouse events, participate in collisions,
    and can own per-frame or delayed tasks through the scheduling mixin.
    """

    def __init__(self, window, texture=None, x=0, y=0, width=40, height=40,
                 name=None, *, color="#55DDE0", z=0):
        """Create and register a sprite with ``window``.

        ``texture`` may be a built-in shape name or a supported image path.
        ``z`` controls draw and hit-test order; larger values are in front.
        """
        super().__init__()
        window._check_alive()
        self.window = window
        self._scheduler = window._scheduler
        self._removed = False
        self._turtle = self._photo = None
        self._render_key = None
        self._animation = None
        self._effects = {}
        self._x = number(x, "x")
        self._y = number(y, "y")
        self._width = number(width, "width", positive=True)
        self._height = number(height, "height", positive=True)
        self._angle = 0.0
        self._visible = True
        self._z = number(z, "z")
        self.name = name
        self._color = color
        ImageColor.getrgb(color)
        self._texture = texture
        window._image(texture, color)  # Fail early for missing/invalid assets.
        window._serial += 1
        self._order = window._serial
        self._shape_name = f"tuge-sprite-{self._order}"
        if not window._headless:
            import turtle
            self._turtle = turtle.RawTurtle(window._screen, visible=False,
                                            undobuffersize=0)
            self._turtle.penup()
            self._turtle.speed(0)
        window.add(self)

    def _check_alive(self):
        self.window._check_alive()
        if self._removed:
            raise RuntimeError("Sprite has been removed")

    @property
    def texture(self):
        return self._texture

    @texture.setter
    def texture(self, value):
        self._check_alive()
        self.window._image(value, self.color)
        self._texture = value

    @property
    def color(self):
        return self._color

    @color.setter
    def color(self, value):
        self._check_alive()
        ImageColor.getrgb(value)
        self._color = value

    @property
    def visible(self):
        return self._visible

    @visible.setter
    def visible(self, value):
        self._check_alive()
        self._visible = bool(value)

    @property
    def is_animating(self):
        return self._animation is not None and not (self._animation.paused or self._animation.finished)

    def pos(self, x=None, y=None):
        """Get ``(x, y)`` or move to a supplied coordinate pair."""
        if x is None and y is None:
            return self.x, self.y
        if x is None or y is None:
            raise TypeError("pos() needs both x and y, or neither")
        self.move_to(x, y)
        return self

    def move_to(self, x, y):
        """Set the sprite's absolute position and return the sprite."""
        x, y = number(x, "x"), number(y, "y")
        self.x, self.y = x, y
        return self

    def move_by(self, dx, dy):
        """Move by a Cartesian offset and return the sprite."""
        return self.move_to(self.x+number(dx, "dx"), self.y+number(dy, "dy"))

    def move(self, distance):
        """Move along the current heading by ``distance`` pixels."""
        distance = number(distance, "distance")
        angle = math.radians(self.angle)
        return self.move_by(distance*math.cos(angle), distance*math.sin(angle))

    def turn(self, degrees):
        """Turn clockwise; positive headings themselves are counterclockwise."""
        self.angle -= number(degrees, "degrees")
        return self

    def turn_left(self, degrees):
        """Turn counterclockwise by ``degrees``."""
        return self.turn(-number(degrees, "degrees"))

    def look_at(self, other):
        """Point this sprite toward another sprite."""
        self.angle = self.direction_to(other)
        return self

    def size(self, width=None, height=None):
        """Get ``(width, height)`` or set both dimensions."""
        if width is None and height is None:
            return self.width, self.height
        if width is None or height is None:
            raise TypeError("size() needs both width and height, or neither")
        width, height = number(width, "width", positive=True), number(height, "height", positive=True)
        self.width, self.height = width, height
        return self

    def distance_to(self, other):
        """Return the center-to-center distance to another sprite."""
        return self.distance_to_point(other.x, other.y)

    def distance_to_point(self, x, y):
        """Return the distance from this sprite to a point."""
        return math.hypot(number(x, "x")-self.x, number(y, "y")-self.y)

    def direction_to(self, other):
        """Return the heading from this sprite to another sprite."""
        return self.direction_to_point(other.x, other.y)

    def direction_to_point(self, x, y):
        """Return the heading from this sprite to a point."""
        return direction(self.x, self.y, number(x, "x"), number(y, "y"))

    def _contains(self, x, y):
        return abs(self.x-x) <= self.width/2 and abs(self.y-y) <= self.height/2

    def is_touching(self, other, kind="box"):
        """Test axis-aligned box or circular overlap with another sprite."""
        if kind not in {"box", "circle"}:
            raise ValueError("collision kind must be 'box' or 'circle'")
        if self._removed or other._removed or self.window is not other.window:
            return False
        if kind == "circle":
            return self.distance_to(other) <= (max(self.width,self.height)+max(other.width,other.height))/2
        return (abs(self.x-other.x) <= (self.width+other.width)/2 and
                abs(self.y-other.y) <= (self.height+other.height)/2)

    def hide(self):
        """Make the sprite invisible while retaining its logical state."""
        self.visible = False
        return self

    def show(self):
        """Make the sprite visible."""
        self.visible = True
        return self

    def front(self):
        """Move the sprite to the front of the current layer order."""
        self.z = max((s.z for s in self.window._sprites), default=0)+1
        return self

    def back(self):
        """Move the sprite behind the current layer order."""
        self.z = min((s.z for s in self.window._sprites), default=0)-1
        return self

    def animate(self, frames, interval=None, loop=True):
        """Play a sequence of built-in or image textures over time."""
        self._check_alive()
        animation = Animation(frames, interval, loop)
        for texture, _ in animation.frames:
            self.window._image(texture, self.color)
        self._animation = animation
        self.texture = animation.frames[0][0]
        return self

    def stop_animation(self):
        """Stop animation and preserve the currently displayed texture."""
        self._animation = None

    def pause_animation(self):
        """Pause the active animation without changing its current frame."""
        if self._animation:
            self._animation.paused = True

    def resume_animation(self):
        """Resume a paused animation."""
        if self._animation:
            self._animation.paused = False

    def play_effect(self, name, *, duration=None, strength=5):
        """Apply a render-only ``ghost``, ``shake``, or ``flash`` effect."""
        self._check_alive()
        self._effects[name] = Effect(name, duration, strength)
        return self

    def stop_effect(self, name):
        """Remove a named render effect immediately."""
        self._effects.pop(name, None)

    def play_sound(self, path):
        """Play a sound through the owning window's audio support."""
        self._check_alive()
        self.window.play_sound(path)

    def _update(self, dt):
        self._emit(event.UPDATE, dt=dt)
        if self._removed:
            return
        if self._animation:
            self.texture = self._animation.tick(dt)
        for name, effect in tuple(self._effects.items()):
            effect.elapsed += dt
            if effect.duration is not None and effect.elapsed >= effect.duration:
                self._effects.pop(name, None)

    def _render(self):
        from PIL import ImageTk
        import turtle
        opacity = .35 if "ghost" in self._effects else 1.0
        flash = self._effects.get("flash")
        show = self.visible and not (flash and int(flash.elapsed*12) % 2)
        if not show:
            self._turtle.hideturtle()
            return
        # Rebuild image only when its appearance changes. Cache source assets,
        # but keep just one transformed image per sprite to bound memory use.
        key = (self.texture, self.color, self.width, self.height, self.angle, opacity)
        if key != self._render_key:
            image = self.window._image(self.texture, self.color)
            image = image.resize((max(1,round(self.width)), max(1,round(self.height))), Image.Resampling.LANCZOS)
            if self.angle:
                image = image.rotate(self.angle, resample=Image.Resampling.BICUBIC, expand=True)
            if opacity != 1:
                image.putalpha(image.getchannel("A").point(lambda value: round(value*opacity)))
            self._photo = ImageTk.PhotoImage(image, master=self.window._root)
            self.window._screen.register_shape(self._shape_name, turtle.Shape("image", self._photo))
            self._turtle.shape(self._shape_name)
            self._render_key = key
        dx, dy = self._effects["shake"].offset() if "shake" in self._effects else (0, 0)
        self._turtle.goto(self.x+dx, self.y+dy)
        self._turtle.showturtle()

    def _dispose(self):
        self._removed = True
        self._events.clear()
        self._effects.clear()
        self._animation = None
        if self._turtle is not None:
            screen = self.window._screen
            for item in set(self._turtle.items + [self._turtle.drawingLineItem,
                             self._turtle.currentLineItem, self._turtle.turtle._item]):
                self.window._canvas.delete(item)
            screen._turtles.remove(self._turtle)
            screen._shapes.pop(self._shape_name, None)
            self._turtle = None
            self._photo = None


class Text(Sprite):
    """A drawable text object with the same lifecycle as a :class:`Sprite`."""
    def __init__(self, window, text="", x=0, y=0, *, font=("Arial", 16, "normal"),
                 align="center", color="#55DDE0", name=None, z=0):
        """Create text at a game coordinate using a Turtle font tuple.

        ``align`` accepts ``left``, ``center``, or ``right``.  Text remains a
        sprite, so it can be layered, hidden, positioned, and given events.
        """
        self._text = str(text)
        self._font = self._normalize_font(font)
        if align not in {"left", "center", "right"}:
            raise ValueError("align must be 'left', 'center', or 'right'")
        self._align = align
        font_size = abs(self._font[1]) if isinstance(self._font[1], (int, float)) else 16
        width = max(1, len(self._text) * font_size * 0.65)
        super().__init__(window, texture=None, x=x, y=y, width=width,
                         height=max(1, font_size * 1.4), name=name,
                         color=color, z=z)

    @staticmethod
    def _normalize_font(font):
        if isinstance(font, str):
            return (font, 16, "normal")
        if not isinstance(font, (tuple, list)) or len(font) != 3:
            raise TypeError("font must be a family name or (family, size, style)")
        family, size, style = font
        if not isinstance(family, str) or not family:
            raise TypeError("font family must be a non-empty string")
        if not isinstance(size, (int, float)) or size == 0:
            raise ValueError("font size must be non-zero")
        return (family, size, str(style))

    @property
    def text(self):
        return self._text

    @text.setter
    def text(self, value):
        self._check_alive()
        self._text = str(value)

    @property
    def font(self):
        return self._font

    @font.setter
    def font(self, value):
        self._check_alive()
        self._font = self._normalize_font(value)

    @property
    def align(self):
        return self._align

    @align.setter
    def align(self, value):
        self._check_alive()
        if value not in {"left", "center", "right"}:
            raise ValueError("align must be 'left', 'center', or 'right'")
        self._align = value

    def _render(self):
        if self._turtle is None:
            return
        self._turtle.clear()
        if not self.visible:
            self._turtle.hideturtle()
            return
        dx, dy = self._effects["shake"].offset() if "shake" in self._effects else (0, 0)
        self._turtle.goto(self.x + dx, self.y + dy)
        self._turtle.setheading(self.angle)
        self._turtle.pencolor(self.color)
        self._turtle.write(self.text, align=self.align, font=self.font, move=False)

def _state_property(name, *, positive=False, angle=False):
    def get(self):
        return getattr(self, "_"+name)
    def set_value(self, value):
        self._check_alive()
        value = number(value, name, positive=positive)
        setattr(self, "_"+name, value % 360 if angle else value)
    return property(get, set_value, doc=f"Sprite {name} in game coordinates.")

for _name in ("x", "y", "width", "height", "angle", "z"):
    setattr(Sprite, _name, _state_property(_name, positive=_name in {"width", "height"}, angle=_name=="angle"))
