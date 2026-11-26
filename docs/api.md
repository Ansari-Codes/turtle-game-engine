# API Reference

The package re-exports the main API from `tuge`: `Window`, `Sprite`, `Text`, `Event`, and `event`.

## Window

`Window(width=800, height=600, title="TUGE", background=None, fps=60, *, headless=False, visible=True, resizable=False)`

Owns the native canvas, sprites, input state, scheduler, and game loop.

### Lifecycle

- `run()`: start the native Tk loop. Headless windows must use `step()`.
- `step(dt)`: manually advance one frame by seconds. Useful for tests.
- `close()`: dispose the window, sprites, timers, listeners, and resources.
- `pause()` / `resume()`: freeze or resume game-time updates.
- `set_background(value)`: set a color or image path.

### Sprite management

- `add(sprite)`: add a sprite belonging to this window.
- `remove(sprite)`: dispose one sprite and its owned work.
- `clear()`: remove all sprites.

### Input

- `key_pressed(key) -> bool`: query held keyboard state.
- `mouse_position() -> (x, y)`: get the latest centered game coordinate.
- `on(event.KEY_DOWN, callback)` and related event methods register input handlers.

### Properties

- `width`, `height`: canvas dimensions; update when a resizable native canvas changes size.
- `resizable=True`: allow the user to resize the native window.
- `title`: native title text, assignable.
- `fps`: positive target frame rate, assignable.

## Sprite

`Sprite(window, texture=None, x=0, y=0, width=40, height=40, name=None, *, color="#55DDE0", z=0)`

A drawable object that supports transforms, events, collisions, animation, effects, audio, and timers.

### State properties

`x`, `y`, `width`, `height`, `angle`, `z`, `visible`, `texture`, `color`, and `name` are assignable. Width and height must be positive. Angles are normalized to `0..360`.

### Movement and geometry

- `pos()` or `pos(x, y)` gets or sets position.
- `move_to(x, y)` and `move_by(dx, dy)` set absolute or relative position.
- `move(distance)` follows the current heading.
- `turn(degrees)`, `turn_left(degrees)`, and `look_at(other)` control heading.
- `size()` or `size(width, height)` gets or sets dimensions.
- `distance_to(other)`, `distance_to_point(x, y)`, `direction_to(other)`, and `direction_to_point(x, y)` provide geometry.
- `is_touching(other, kind="box")` checks axis-aligned box or circle overlap.

### Visibility and layers

- `hide()` / `show()` toggle visibility.
- `front()` / `back()` change z-order.
- Hidden sprites still update and participate in collisions; they are excluded from mouse hit testing.

### Animation and effects

- `animate(frames, interval=None, loop=True)` plays built-in textures or image paths.
- `pause_animation()`, `resume_animation()`, `stop_animation()` control playback.
- `is_animating` reports active non-paused animation.
- `play_effect("ghost" | "shake" | "flash", duration=None, strength=5)` adds a render-only effect.
- `stop_effect(name)` removes an effect.

## Text

`Text(window, text="", x=0, y=0, *, font=("Arial", 16, "normal"), align="center", color="#55DDE0", name=None, z=0)`

A `Sprite` subclass rendered with Turtle text. Assign `text`, `font`, or `align` after construction. Alignment accepts `left`, `center`, or `right`.

## Events

Event constants are available as `tuge.event.START`, `UPDATE`, `CLOSE`, `KEY_DOWN`, `KEY_UP`, `MOUSE_DOWN`, `MOUSE_UP`, `MOUSE_MOVE`, `MOUSE_ENTER`, `MOUSE_LEAVE`, and `CLICK`.

Both windows and sprites support:

- `on(type, callback)`: register `callback(event)`.
- `once(type, callback)`: register a one-shot callback.
- `off(type, callback=None)`: remove one callback or all callbacks for that type.

An `Event` contains `type` and `target`. Mouse events add `x`, `y`, and `button`; keyboard events add lowercase `key`; update events add elapsed `dt`.

## Timers

Windows and sprites support the scheduling methods:

- `after(seconds, callback, name=None)` runs once.
- `every(seconds, callback, name=None)` repeats.
- `forever(callback, name=None)` runs once per unpaused frame and receives `dt`.
- `stop(name_or_task)` cancels owned work.

Task names are scoped to their owner. Scheduling the same name replaces the previous task. Pausing stops game-time progression.

## Built-in textures and limits

Built-in texture names are `square`, `circle`, `triangle`, `arrow`, `classic`, and `turtle`. Image paths may point to GIF, PNG, or JPEG files. Collisions and mouse hit tests use axis-aligned bounds and ignore rotation, transparency, and effect offsets. TUGE 0.1 has no physics solver, camera, music API, or named animation library.
