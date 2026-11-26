"""A small Flappy Bird-style game using TUGE circles and squares."""
import random

from tuge import Sprite, Text, Window, event


WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
PIPE_WIDTH = 70
PIPE_GAP = 155
PIPE_SPEED = 210
BIRD_X = -220


class FlappyBirdGame:
    def __init__(self, *, headless=False):
        self.win = Window(
            WINDOW_WIDTH,
            WINDOW_HEIGHT,
            title="TUGE Flappy Bird | Space/Up: flap | R: restart | Esc: quit",
            background="#79C7E8",
            fps=60,
            headless=headless,
        )
        self.bird = Sprite(
            self.win, texture="circle", x=BIRD_X, width=34, height=34,
            color="#FFD166", z=2,
        )
        self.score_text = Text(
            self.win, "Score: 0", x=0, y=WINDOW_HEIGHT / 2 - 45,
            font=("Arial", 24, "bold"), color="#FFFFFF", z=3,
        )
        self.status_text = Text(
            self.win, "", x=0, y=0, font=("Arial", 22, "bold"),
            color="#FFFFFF", z=3,
        )
        self.pipes = []
        self.velocity = 0.0
        self.score = 0
        self.game_over = False
        self.score_text.text = "Score: 0"
        self.status_text.text = ""
        self.random = random.Random()
        self.win.forever(self.update, name="game")
        self.win.on(event.KEY_DOWN, self._key_down)
        self.reset()

    def _make_pipe_pair(self, x):
        gap_center = self.random.randint(-100, 90)
        bottom_edge = gap_center - PIPE_GAP / 2
        top_edge = gap_center + PIPE_GAP / 2
        bottom_height = bottom_edge + WINDOW_HEIGHT / 2
        top_height = WINDOW_HEIGHT / 2 - top_edge
        bottom = Sprite(
            self.win, texture="square", x=x,
            y=-WINDOW_HEIGHT / 2 + bottom_height / 2,
            width=PIPE_WIDTH, height=bottom_height, color="#2E8B57",
        )
        top = Sprite(
            self.win, texture="square", x=x,
            y=top_edge + top_height / 2,
            width=PIPE_WIDTH, height=top_height, color="#2E8B57",
        )
        self.pipes.append({"top": top, "bottom": bottom, "scored": False})

    def _remove_pipe_pair(self, pipe_pair):
        self.win.remove(pipe_pair["top"])
        self.win.remove(pipe_pair["bottom"])
        self.pipes.remove(pipe_pair)

    def reset(self):
        for pipe_pair in tuple(self.pipes):
            self._remove_pipe_pair(pipe_pair)
        self.bird.pos(BIRD_X, 0)
        self.velocity = 0.0
        self.score = 0
        self.game_over = False
        self._make_pipe_pair(180)
        self._make_pipe_pair(480)
        self._make_pipe_pair(780)
        self._update_title()

    def _update_title(self, message=None):
        status = message or f"Score: {self.score}"
        self.score_text.text = f"Score: {self.score}"
        self.status_text.text = message or ""
        self.win.title = f"TUGE Flappy Bird | {status} | Space/Up: flap | R: restart | Esc: quit"

    def _end_game(self):
        self.game_over = True
        self._update_title("Game over - press R to restart")

    def _key_down(self, pressed):
        if pressed.key == "escape":
            self.win.close()
        elif pressed.key == "r":
            self.reset()
        elif pressed.key in {"space", "up"} and not self.game_over:
            self.velocity = 390

    def update(self, dt):
        if self.game_over:
            return

        self.velocity -= 980 * dt
        self.bird.move_by(0, self.velocity * dt)
        if abs(self.bird.y) + self.bird.height / 2 >= self.win.height / 2:
            self._end_game()
            return

        for pipe_pair in tuple(self.pipes):
            top = pipe_pair["top"]
            bottom = pipe_pair["bottom"]
            top.move_by(-PIPE_SPEED * dt, 0)
            bottom.move_by(-PIPE_SPEED * dt, 0)

            if self.bird.is_touching(top) or self.bird.is_touching(bottom):
                self._end_game()
                return

            if not pipe_pair["scored"] and top.x < self.bird.x:
                pipe_pair["scored"] = True
                self.score += 1

            # Remove both pillars when past the bird or at the left border.
            if top.x < self.bird.x or top.x - top.width / 2 <= -self.win.width / 2:
                self._remove_pipe_pair(pipe_pair)

        if not self.pipes or self.pipes[-1]["top"].x < self.win.width / 2 - 180:
            self._make_pipe_pair(self.win.width / 2 + PIPE_WIDTH)
        self._update_title()

    def run(self):
        self.win.run()


def main():
    FlappyBirdGame().run()


if __name__ == "__main__":
    main()