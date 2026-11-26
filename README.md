# TUGE: Turtle Game Engine

TUGE is a small toolkit for making simple 2D games in Python. It is built on
Python's Turtle and Tkinter libraries, with Pillow for loading and resizing
images. TUGE gives you a few ready-made building blocks so you can focus on
your game instead of writing every part of the window and game loop yourself.

The current version is an early prototype: **0.1.0**. It is best for learning,
experiments, and small games.

## What is a game engine?

Think of a game as a little stage:

| TUGE part | What it does |
| --- | --- |
| `Window` | The stage where your game appears |
| `Sprite` | A character, enemy, coin, button, or other picture |
| `Text` | A score, instruction, or other label |
| Events | Let your game react to keys and mouse clicks |
| Timers | Run something later or repeat it |

TUGE handles drawing the sprites and checking simple collisions. Your Python
code decides what the game should do.

## Install TUGE

You need Python 3.10 or newer. Tkinter is included with many Python installers,
including the standard Windows installer. Pillow is installed along with TUGE.

Open PowerShell in the project folder and run:

```powershell
python --version
python -m pip install -e .
```

The `-e .` command installs this project in editable mode. That means Python
can find `tuge` while you work on the project.

## Try a game

Run these commands from the project folder:

| Example | Command | Try this |
| --- | --- | --- |
| Hello | `python examples/hello.py` | See a sprite move |
| Collect Coins | `python examples/collect_coins.py` | Move around and collect coins |
| Animation Effects | `python examples/animation_effects.py` | Click robots to see effects |
| Timers and Events | `python examples/timers_and_events.py` | Explore clicks and timers |
| Tic-Tac-Toe | `python examples/tic_tac_toe.py` | Play with mouse clicks |
| Snake | `python examples/snake.py` | Move, grow, and avoid collisions |
| Flappy Bird | `python examples/flappy_bird.py` | Try a scrolling obstacle game |
| Avoid to Touch | `python examples/avoid-to-touch/game.py` | Aim, shoot, collect power-ups, and use your lives |
| Space Shooters | `python examples/space-shooters/spaceshooters.py` | Move with left/right, shoot with Space |

In **Collect Coins**, use WASD or the arrow keys to move, press P to pause, and
press Escape to quit. In **Avoid to Touch**, hold the left mouse button to fire;
Space restarts after game over, and Escape quits. In **Space Shooters**, use
left/right to move and Space to shoot; click the restart button after game over.
Some examples have their own instructions in the window title or on screen.

## Make your first game

This small coin game shows the main ideas: a window, two sprites, keyboard
input, movement, a collision, and a score. Save it as `my_first_game.py` in the
project folder, then run `python my_first_game.py`.

```python
from random import randint
import math
import tuge

win = tuge.Window(
    width=800,
    height=600,
    title="Coin Collector",
    background="#152238",
)

player = tuge.Sprite(
    win, texture="turtle",
    width=42, height=42,
    z=2,
)
coin = tuge.Sprite(
    win, texture="circle",
    width=28, height=28,
    color="#FFD166",
    z=1,
)
score_text = tuge.Text(
    win, "Coins: 0",
    x=0, y=270,
    font=("Arial", 18, "bold"),
    color="#FFFFFF",
    z=10,
)

score = 0

def place_coin():
    coin.pos(randint(-365, 365), randint(-265, 265))

def update(dt):
    global score

    # Work out which direction the keys are pointing.
    dx = int(win.key_pressed("right") or win.key_pressed("d"))
    dx -= int(win.key_pressed("left") or win.key_pressed("a"))
    dy = int(win.key_pressed("up") or win.key_pressed("w"))
    dy -= int(win.key_pressed("down") or win.key_pressed("s"))

    # Divide by the length so diagonal movement is not faster.
    length = math.hypot(dx, dy)
    if length:
        player.move_by(dx / length * 220 * dt, dy / length * 220 * dt)

    # Keep the whole player inside the 800 by 600 window.
    player.x = max(-379, min(379, player.x))
    player.y = max(-279, min(279, player.y))

    if player.is_touching(coin):
        score += 1
        score_text.text = f"Coins: {score}"
        player.play_effect("flash", duration=0.25)
        place_coin()

def handle_key(event):
    if event.key == "escape":
        win.close()

place_coin()
win.forever(update)
win.on(tuge.event.KEY_DOWN, handle_key)
win.run()
```

### What is `dt`?

`dt` means **delta time**: the number of seconds since the last frame. The
example moves `220 * dt` pixels each second. Using `dt` helps the player move
at a similar speed on computers that draw frames at different speeds.

`win.forever(update)` asks TUGE to call `update(dt)` once per frame. The
function checks the held keys, moves the player, and checks whether the player
touches the coin.

## Important ideas

### Positions and directions

The middle of the window is `(0, 0)`. Imagine a graph:

- Moving right makes `x` bigger; moving left makes it smaller.
- Moving up makes `y` bigger; moving down makes it smaller.
- In an 800 by 600 window, the edges are about `x = -400..400` and
  `y = -300..300`.
- Angles are degrees: `0` points right and `90` points up.

For example, `player.move_by(10, 0)` moves the player 10 pixels right.
`player.move(10)` moves 10 pixels in the direction the sprite is facing.

### Sprites and layers

Create a picture with `Sprite(win, ...)`. You can give it a built-in shape or an
image path. Change its position or size later:

```python
player.move_to(50, 20)  # Put its center at x=50, y=20
player.move_by(-5, 0)   # Move 5 pixels left
player.size(60, 40)     # Set width and height
player.angle = 45       # Point diagonally up and right
```

Sprites with larger `z` values are drawn in front of sprites with smaller
values. For example, a player at `z=2` can appear above a background at `z=0`.

### Text

Use `Text` for scores and instructions. It is also a sprite, so you can move it
and choose which layer it appears on:

```python
label = tuge.Text(win, "Level 1", x=0, y=250, z=10)
label.text = "Level 2"
```

### Keyboard, mouse, and events

Use `key_pressed()` inside an update function for keys that should work while
held down. Use an event for a single action, such as pressing Escape:

```python
def key_down(e):
    if e.key == "space":
        player.turn(15)

win.on(tuge.event.KEY_DOWN, key_down)
```

Both windows and sprites can listen for events with `on`, `once`, and `off`.
For example, `sprite.on(tuge.event.CLICK, callback)` runs when that sprite is
clicked. A mouse click event includes the mouse position and button.

Useful continuous mouse checks:

```python
mouse_x, mouse_y = win.mouse_position()
if win.mouse_down():
    print("The left mouse button is held")
```

### Collisions

Ask whether two sprites overlap:

```python
if player.is_touching(coin):
    print("You collected the coin!")
```

The default collision check uses rectangular boxes. You can also use
`player.is_touching(coin, kind="circle")`. These checks are simple: they do not
account for rotation or transparent parts of an image.

### Timers

Timers are useful for spawning enemies, giving a bonus after a delay, or
repeating an action:

```python
win.after(2, show_message)           # Run once after 2 seconds
win.every(1, spawn_enemy, "spawner") # Run about once each second
win.stop("spawner")                  # Stop that repeating timer
```

`after()` and `every()` callbacks do not receive arguments.
`win.forever(callback)` runs every frame and passes in `dt`. You can also put
timers on a sprite. Removing a sprite also removes the timers that belong to it.

### Effects and animation

Sprites can play simple visual effects:

```python
player.play_effect("shake", duration=0.4, strength=8)
player.play_effect("flash", duration=0.5)
player.play_effect("ghost")  # Make it partly transparent
```

To animate, give `animate()` a list of image paths:

```python
player.animate(["walk1.gif", "walk2.gif"], interval=0.1, loop=True)
```

TUGE can load GIF, PNG, and JPEG images. Animated GIF files use their first
frame; for a sprite animation, pass the separate frame images yourself. SVG
files need to be converted to PNG before TUGE can use them as sprites.

### Resizing the window

Pass `resizable=True` to let the player resize a normal game window:

```python
win = tuge.Window(width=800, height=600, resizable=True)
```

`win.width` and `win.height` tell you the current canvas size. Your game can use
those values to move its borders, keep the player on screen, or reposition the
score when the window changes size.

## TUGE compared with Pygame

Both tools let you make games with Python, but they suit different jobs.

| | TUGE | Pygame |
| --- | --- | --- |
| Good for | Learning the basics and making small 2D games | More control and a wider range of 2D games |
| Getting started | A small API: create a window, sprites, and callbacks | More parts to learn, such as surfaces, events, and the game loop |
| Drawing | Turtle/Tkinter handles drawing for you | You control drawing more directly with surfaces and drawing functions |
| Collisions | Simple box or circle checks are built in | You choose or build the collision system you need |
| Speed and scale | Best for small projects; many sprites can slow it down | Usually a better fit for larger, busier games |
| Sound | Windows WAV playback; one sound at a time | More audio features, including mixing and music |
| Extra features | Basic input, timers, animation, and visual effects | Broader tools and a larger community of examples and add-ons |

### Why choose TUGE?

- **Less setup in your game code:** TUGE already has sprites, text, timers, and
  basic collisions.
- **Easy to read:** You can often understand a small TUGE game by following
  just a few functions.
- **Good for learning:** Try moving a sprite, checking a collision, or reacting
  to a key without first building all those systems yourself.
- **Headless tests:** You can test some game logic without opening a window.

### What are the trade-offs?

- TUGE uses Turtle and Tkinter underneath, so it is not as fast or flexible as a
  game-focused library for large projects.
- Collisions are basic, and there is no physics engine or camera system.
- Animation is simple, and there is no built-in gamepad support or music mixer.
- Sound playback is limited to WAV files on Windows and plays one sound at a
  time.

**A simple rule:** choose TUGE to learn and make small games. Choose Pygame if
you need more control, better support for larger games, or more audio and input
features. Pygame also takes time to learn; it is not automatically easier or
harder for everyone.

## Pausing and closing a window

```python
win.pause()   # Stop game-time updates and timers
win.resume()  # Continue them
win.close()   # Close the window and clean up its sprites
```

Keyboard input stays active while paused, so you can use a key to resume. To
make a window resizable, use `Window(..., resizable=True)`.

## Tests and current limits

Run the logic tests from the project folder:

```powershell
python -m unittest discover -s tests -v
python -m tests.gui_smoke
```

Logic tests can use `Window(headless=True)` and `win.step(dt)` without showing
a window. The GUI smoke test uses Tkinter, so it needs a working desktop.
Importing `tuge` by itself does not open a window. GUI operations should run on
the main thread.

TUGE 0.1 is still a prototype. It does not include a physics engine, camera,
gamepad support, music mixer, or advanced collision shapes. FPS is a target,
not a promise that every computer will draw exactly that many frames per
second. WAV playback is supported on Windows; other platforms raise
`NotImplementedError`.

## More documentation

- [Getting started](docs/getting-started.md)
- [API reference](docs/api.md)
- [Runnable examples](docs/examples.md)
- [Architecture notes](docs/architecture.md)

The `tuge/` folder contains the engine, `examples/` contains sample games and
their assets, `tests/` contains checks, and `docs/` contains the reference
manual. The package you import is named `tuge`.
