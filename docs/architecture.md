# Architecture

## Directory layout

```text
TurtleGameEngine/
|-- tuge/                 Engine package
|   |-- window.py         Lifecycle, input, rendering, asset cache
|   |-- sprite.py         Sprite and Text objects
|   |-- events.py         Event dataclass and listener dispatch
|   |-- event.py          Event-name constants
|   |-- scheduler.py      Timers and per-frame callbacks
|   |-- animation.py      Texture frame playback
|   |-- effects.py        Render-only effects
|   `-- utils.py          Numeric validation and geometry
|-- examples/             Runnable games and bundled assets
|-- tests/                Logic and GUI smoke tests
|-- docs/                 Markdown and GitHub Pages HTML
|-- README.md             Project overview
`-- pyproject.toml        Packaging metadata
```

## Runtime flow

A normal `Window.run()` schedules frames on Tk. Each frame calculates elapsed time, advances the scheduler, emits `UPDATE`, updates sprites, renders them in `(z, creation order)`, and asks Turtle to redraw. A headless `Window` follows the same update path when `step(dt)` is called, but skips rendering.

## Ownership

A window owns its sprites and the shared scheduler. Removing a sprite cancels its tasks, clears listeners, and makes it impossible to re-add. Closing a window disposes all sprites and releases the Tk resources. This ownership model keeps callbacks from running after their objects are gone.

## Input routing

Tk events are converted into game-coordinate events. Keyboard state is held on the window. Mouse hit testing searches visible sprites from highest to lowest z-order. A sprite receives `CLICK` only when press and release happen on that same sprite; the window receives a canvas click for a completed press/release sequence.

## Rendering model

Sprites are logical objects backed by internal `RawTurtle` instances. Built-in shapes are generated with Pillow; image sources are cached. Position and collision geometry remain unrotated even when the rendered image is rotated. Effects alter only the rendered result.

## Testing model

Most behavior is testable without a display using `Window(headless=True)` and `step(dt)`. The GUI smoke test uses a hidden real Tk/Turtle window to verify canvas integration, while unit tests cover lifecycle, timing, input, collision, animation, and asset handling.
