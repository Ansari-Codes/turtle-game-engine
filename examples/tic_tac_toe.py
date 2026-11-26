"""A click-driven Tic-Tac-Toe game with computer and two-player modes."""

from tuge import Sprite, Text, Window, event


BOARD_SIZE = 3
CELL_SIZE = 110
CELL_GAP = 10
CELL_STEP = CELL_SIZE + CELL_GAP


class TicTacToeGame:

    def __init__(self, *, headless=False):
        self.win = Window(
            560,
            700,
            title="TUGE Tic-Tac-Toe",
            background="#102A43",
            fps=60,
            headless=headless,
        )

        self.mode = None
        self.current_player = "X"
        self.game_over = False

        self.status = Text(
            self.win,
            "",
            y=260,
            font=("Arial", 24, "bold"),
            color="#F0F4F8",
            z=3,
        )

        self.cells = {}
        self.marks = {}

        for row in range(BOARD_SIZE):
            for column in range(BOARD_SIZE):

                x = (column - 1) * CELL_STEP
                y = (1 - row) * CELL_STEP

                cell = Sprite(
                    self.win,
                    x=x,
                    y=y,
                    width=CELL_SIZE,
                    height=CELL_SIZE,
                    color="#243B53",
                    z=0,
                )

                label = Text(
                    self.win,
                    "",
                    x=x,
                    y=y - 23,
                    font=("Arial", 48, "bold"),
                    color="#F6AD55",
                    z=1,
                )

                cell.on(
                    event.CLICK,
                    lambda e, r=row, c=column: self.play(r, c)
                )

                label.on(
                    event.CLICK,
                    lambda e, r=row, c=column: self.play(r, c)
                )

                self.cells[(row, column)] = cell
                self.marks[(row, column)] = label

        self.board = [
            ["" for _ in range(BOARD_SIZE)]
            for _ in range(BOARD_SIZE)
        ]

        self._create_mode_menu()

        self.win.on(
            event.KEY_DOWN,
            self._key_down
        )

    def _create_mode_menu(self):

        self.menu_title = Text(
            self.win,
            "TIC-TAC-TOE",
            y=150,
            font=("Arial", 34, "bold"),
            color="#F0F4F8",
            z=10,
        )

        self.menu_subtitle = Text(
            self.win,
            "Choose a game mode",
            y=100,
            font=("Arial", 18, "normal"),
            color="#BCCCDC",
            z=10,
        )

        self.computer_button = Sprite(
            self.win,
            x=0,
            y=30,
            width=260,
            height=65,
            color="#2C7A7B",
            z=9,
        )

        self.computer_text = Text(
            self.win,
            "VS COMPUTER",
            x=0,
            y=23,
            font=("Arial", 18, "bold"),
            color="#FFFFFF",
            z=10,
        )

        self.friend_button = Sprite(
            self.win,
            x=0,
            y=-60,
            width=260,
            height=65,
            color="#2C7A7B",
            z=9,
        )

        self.friend_text = Text(
            self.win,
            "VS FRIEND",
            x=0,
            y=-67,
            font=("Arial", 18, "bold"),
            color="#FFFFFF",
            z=10,
        )

        self.computer_button.on(
            event.CLICK,
            lambda e: self.start("computer")
        )

        self.computer_text.on(
            event.CLICK,
            lambda e: self.start("computer")
        )

        self.friend_button.on(
            event.CLICK,
            lambda e: self.start("friend")
        )

        self.friend_text.on(
            event.CLICK,
            lambda e: self.start("friend")
        )

        self._set_board_visible(False)

    def _set_board_visible(self, visible):

        for cell in self.cells.values():
            if visible:
                cell.show()
            else:
                cell.hide()

        for label in self.marks.values():
            if visible:
                label.show()
            else:
                label.hide()

    def _set_menu_visible(self, visible):

        objects = (
            self.menu_title,
            self.menu_subtitle,
            self.computer_button,
            self.computer_text,
            self.friend_button,
            self.friend_text,
        )

        for obj in objects:
            if visible:
                obj.show()
            else:
                obj.hide()

    def start(self, mode):

        self.mode = mode

        self._set_menu_visible(False)
        self._set_board_visible(True)

        self.reset()

    def reset(self):

        if self.mode is None:
            return

        self.win.stop("computer")

        self.board = [
            ["" for _ in range(BOARD_SIZE)]
            for _ in range(BOARD_SIZE)
        ]

        self.current_player = "X"
        self.game_over = False

        for position, label in self.marks.items():
            label.text = ""
            self.cells[position].color = "#243B53"

        if self.mode == "computer":
            self.status.text = "Your turn: X"
        else:
            self.status.text = "Your turn: X"

        self.win.title = (
            "TUGE Tic-Tac-Toe | "
            + ("VS Computer" if self.mode == "computer" else "VS Friend")
            + " | R: restart | Esc: quit"
        )

    def play(self, row, column):

        if self.game_over:
            return

        if self.board[row][column]:
            return

        if self.mode == "computer" and self.current_player != "X":
            return

        mark = self.current_player

        self._place(
            row,
            column,
            mark
        )

        if self._finish_if_needed(mark):
            return

        if self.mode == "computer":

            self.current_player = "O"

            self.status.text = "Computer is thinking..."

            self.win.after(
                0.25,
                self.computer_move,
                name="computer"
            )

        else:

            self.current_player = (
                "O" if self.current_player == "X"
                else "X"
            )

            self.status.text = (
                f"Your turn: {self.current_player}"
            )

    def computer_move(self):

        if self.game_over:
            return

        if self.mode != "computer":
            return

        move = self._best_move()

        if move is None:
            return

        self._place(
            *move,
            "O"
        )

        if self._finish_if_needed("O"):
            return

        self.current_player = "X"

        self.status.text = "Your turn: X"

    def _place(self, row, column, mark):

        self.board[row][column] = mark

        label = self.marks[(row, column)]

        label.text = mark

        label.color = (
            "#F6AD55"
            if mark == "X"
            else "#63B3ED"
        )

        self.cells[(row, column)].color = "#334E68"

    def _finish_if_needed(self, mark):

        if self._has_won(mark):

            self.game_over = True

            self.status.text = (
                f"{mark} wins! Press R to play again"
            )

            self.win.title = (
                f"TUGE Tic-Tac-Toe | "
                f"{mark} wins! | R: restart | Esc: quit"
            )

            return True

        if all(
            value
            for row in self.board
            for value in row
        ):

            self.game_over = True

            self.status.text = (
                "Draw! Press R to play again"
            )

            self.win.title = (
                "TUGE Tic-Tac-Toe | "
                "Draw | R: restart | Esc: quit"
            )

            return True

        return False

    def _has_won(self, mark):

        lines = list(self.board)

        lines += [
            [
                self.board[row][column]
                for row in range(BOARD_SIZE)
            ]
            for column in range(BOARD_SIZE)
        ]

        lines += [
            [
                self.board[index][index]
                for index in range(BOARD_SIZE)
            ],
            [
                self.board[index][BOARD_SIZE - index - 1]
                for index in range(BOARD_SIZE)
            ],
        ]

        return any(
            all(value == mark for value in line)
            for line in lines
        )

    def _best_move(self):

        empty = [
            (row, column)
            for row in range(BOARD_SIZE)
            for column in range(BOARD_SIZE)
            if not self.board[row][column]
        ]

        # Computer can win.
        for move in empty:

            row, column = move

            self.board[row][column] = "O"

            wins = self._has_won("O")

            self.board[row][column] = ""

            if wins:
                return move

        # Block the player.
        for move in empty:

            row, column = move

            self.board[row][column] = "X"

            wins = self._has_won("X")

            self.board[row][column] = ""

            if wins:
                return move

        # Prefer center.
        for move in (
            (1, 1),
            (0, 0),
            (0, 2),
            (2, 0),
            (2, 2),
        ):
            if move in empty:
                return move

        return empty[0] if empty else None

    def _key_down(self, pressed):

        if pressed.key == "escape":

            self.win.close()

        elif pressed.key == "r":

            if self.mode is not None:
                self.reset()

    def run(self):

        self.win.run()


def main():

    TicTacToeGame().run()


if __name__ == "__main__":

    main()
