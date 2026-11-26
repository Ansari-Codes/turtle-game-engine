# TUGE Documentation

TUGE is a small Python 2D game engine built on Turtle, Tkinter, and Pillow. It is designed for learning projects that need sprites, input, timers, collisions, effects, and a straightforward game loop.

## Contents

- [Getting started](getting-started.md): installation and your first game.
- [API reference](api.md): public classes, methods, events, and properties.
- [Examples](examples.md): runnable demos and controls.
- [Architecture](architecture.md): package layout and runtime model.

## Requirements

- Python 3.10 or newer
- Tkinter, included with the standard Windows Python installer
- Pillow 10 or newer

## Quick example

```python
import tuge

win = tuge.Window(800, 600, title="My game", background="#152238")
player = tuge.Sprite(win, texture="turtle", width=60, height=50)

player.forever(lambda dt: player.move(120 * dt), name="movement")
win.on(tuge.event.KEY_DOWN, lambda e: win.close() if e.key == "escape" else None)
win.run()
```

The game coordinate origin is at the center of the window. X increases to the right and Y increases upward.
