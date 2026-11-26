"""A grid-based Snake game using keyboard state, timers and collisions."""
from tuge import Sprite, Text, Window, event
import random

GRID_SIZE = 21
CELL_SIZE = 25
MOVE_INTERVAL = 0.12


class SnakeGame:
    def __init__(self, *, headless=False):
        self.win = Window(
            GRID_SIZE * CELL_SIZE,
            GRID_SIZE * CELL_SIZE + 80,
            title="TUGE Snake | Arrow keys/WASD | R: restart | Esc: quit",
            background="#102A43",
            fps=60,
            headless=headless,
        )
        self.score_text = Text(
            self.win,
            "Score: 0",
            y=GRID_SIZE * CELL_SIZE / 2 - 28,
            font=("Arial", 20, "bold"),
            color="#F0F4F8",
            z=3,
        )
        self.status = Text(
            self.win,
            "",
            font=("Arial", 22, "bold"),
            color="#F6AD55",
            z=3,
        )
        self.food = Sprite(
            self.win,
            texture="square",
            width=CELL_SIZE - 5,
            height=CELL_SIZE - 5,
            color="#F56565",
            z=1,
        )
        self.body = []
        self.direction = (1, 0)
        self.next_direction = self.direction
        self.food_position = (0, 0)
        self.score = 0
        self.elapsed = 0.0
        self.game_over = False
        self.win.on(event.KEY_DOWN, self._key_down)
        self.win.forever(self.update, name="game")
        self.reset()

    def reset(self):
        for segment in self.body:
            self.win.remove(segment)
        self.body = []
        for position in ((0, 0), (-1, 0), (-2, 0)):
            self.body.append(self._new_segment(position, len(self.body) == 0))
        self.direction = (1, 0)
        self.next_direction = self.direction
        self.score = 0
        self.elapsed = 0.0
        self.game_over = False
        self.status.text = ""
        self.score_text.text = "Score: 0"
        self._place_food()

    def _new_segment(self, position, head):
        return Sprite(
            self.win,
            texture="circle" if head else "square",
            x=position[0] * CELL_SIZE,
            y=position[1] * CELL_SIZE,
            width=CELL_SIZE - 3,
            height=CELL_SIZE - 3,
            color="#63B3ED" if head else "#2C7A7B",
            z=2 if head else 1,
        )

    def _place_food(self):
        occupied = {
            (
                round(segment.x / CELL_SIZE),
                round(segment.y / CELL_SIZE)
            )
            for segment in self.body
        }

        limit = GRID_SIZE // 2

        available = [
            (x, y)
            for y in range(-limit, limit + 1)
            for x in range(-limit, limit + 1)
            if (x, y) not in occupied
        ]

        if not available:
            return

        x, y = random.choice(available)

        self.food_position = (x, y)

        self.food.pos(
            x * CELL_SIZE,
            y * CELL_SIZE
        )

    def update(self, dt):
        if self.game_over:
            return
        self.elapsed += dt
        if self.elapsed < MOVE_INTERVAL:
            return
        self.elapsed -= MOVE_INTERVAL
        self.direction = self.next_direction
        head_position = (round(self.body[0].x / CELL_SIZE),
                         round(self.body[0].y / CELL_SIZE))
        new_head = (head_position[0] + self.direction[0],
                    head_position[1] + self.direction[1])
        limit = GRID_SIZE // 2
        eating = new_head == self.food_position
        occupied = {(round(segment.x / CELL_SIZE), round(segment.y / CELL_SIZE))
                    for segment in self.body[:-1] if not eating}
        if (abs(new_head[0]) > limit or abs(new_head[1]) > limit
                or new_head in occupied):
            self._end_game()
            return

        self.body[0].pos(new_head[0] * CELL_SIZE, new_head[1] * CELL_SIZE)
        for index in range(1, len(self.body)):
            previous = self.body[index - 1]
            self.body[index].pos(previous.x, previous.y)
        if eating:
            tail = self.body[-1]
            tail_position = (round(tail.x / CELL_SIZE), round(tail.y / CELL_SIZE))
            self.body.append(self._new_segment(tail_position, False))
            self.score += 1
            self.score_text.text = f"Score: {self.score}"
            self._place_food()

    def _end_game(self):
        self.game_over = True
        self.status.text = "Game over! Press R to restart"
        self.win.title = f"TUGE Snake | Score: {self.score} | R: restart | Esc: quit"

    def _key_down(self, pressed):
        if pressed.key == "escape":
            self.win.close()
        elif pressed.key == "r":
            self.reset()
        else:
            directions = {
                "up": (0, 1), "w": (0, 1),
                "down": (0, -1), "s": (0, -1),
                "left": (-1, 0), "a": (-1, 0),
                "right": (1, 0), "d": (1, 0),
            }
            requested = directions.get(pressed.key)
            if requested and requested != (-self.direction[0], -self.direction[1]):
                self.next_direction = requested

    def run(self):
        self.win.run()


def main():
    SnakeGame().run()


if __name__ == "__main__":
    main()