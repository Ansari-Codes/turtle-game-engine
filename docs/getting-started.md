# Getting Started

## Install

From the repository root:

```powershell
python -m pip install -e .
```

TUGE requires Python 3.10+, Tkinter, and Pillow. Importing `tuge` does not open a window; a window is created only when `Window` is instantiated.

## First game

```python
import tuge

win = tuge.Window(800, 600, title="Moving turtle", background="#152238", fps=60)
player = tuge.Sprite(win, texture="turtle", width=60, height=50)

def update(dt):
    player.move(100 * dt)
    player.turn(60 * dt)

player.forever(update, name="movement")
win.on(tuge.event.KEY_DOWN, lambda e: win.close() if e.key == "escape" else None)
win.run()
```

Use elapsed time (`dt`) for movement so the game behaves consistently across frame rates.

## Headless testing

A headless window has no Tk interface and is advanced explicitly:

```python
from tuge import Window, Sprite

win = Window(headless=True)
player = Sprite(win)
player.forever(lambda dt: player.move(100 * dt))
win.step(0.5)
assert player.x == 50
win.close()
```

## Coordinate system

The window center is `(0, 0)`. A window of 800 by 600 has approximate visible bounds of `x = -400..400` and `y = -300..300`. Headings are degrees: `0` points right and `90` points up. `turn()` uses clockwise-positive rotation; `turn_left()` is counterclockwise.

## Common loop controls

- `win.run()` starts the Tk event loop.
- `win.close()` releases the window and all owned sprites.
- `win.pause()` freezes game-time work while leaving input active.
- `win.resume()` continues updates.
- `win.forever(callback)` schedules a callback receiving `dt` every frame.

## Run examples

```powershell
python -m examples.hello
python -m examples.collect_coins
python -m examples.animation_effects
python -m examples.timers_and_events
python -m examples.tic_tac_toe
python -m examples.snake
python examples/flappy_bird.py
```
