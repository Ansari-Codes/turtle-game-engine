# Examples

All examples are under `examples/` and can be launched from the repository root.

| Example | Command | Main concepts |
| --- | --- | --- |
| Hello | `python -m examples.hello` | movement, pause, keyboard input |
| Collect Coins | `python -m examples.collect_coins` | continuous input, collision, score |
| Animation Effects | `python -m examples.animation_effects` | image frames, click events, effects |
| Timers and Events | `python -m examples.timers_and_events` | click callbacks, `after`, `every`, `forever` |
| Tic-Tac-Toe | `python -m examples.tic_tac_toe` | sprite clicks, text, delayed turns, game state |
| Snake | `python -m examples.snake` | keyboard state, grid movement, growth, collision |
| Flappy Bird | `python examples/flappy_bird.py` | gravity, scrolling obstacles, restart |

## Assets

The animation example uses the bundled files in `examples/assets/`. Stable asset paths should be built with `Path(__file__).parent` so a script works regardless of the current directory.

## Designing a new game

1. Create a `Window` with a title, dimensions, background, and frame target.
2. Create sprites and text using the window.
3. Put continuous work in a `forever` callback or an `UPDATE` listener.
4. Use event callbacks for discrete keyboard and mouse actions.
5. Use `dt` for time-based movement and named timers for delayed work.
6. Close on `escape` and provide a restart path for game-over states.
