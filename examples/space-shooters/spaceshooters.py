from tuge import Sprite, Text, Window, event

import random


WIDTH = 540
HEIGHT = 720

PLAYER_SPEED = 300
ENEMY_SPEED = 150
BULLET_SPEED = 500

score = 0
game_over = False


game = Window(
    width=WIDTH,
    height=HEIGHT,
    title="Space Shooters",
    background="#080b18",
    fps=60,
)


player = Sprite(
    game,
    x=0,
    y=-HEIGHT // 2 + 50,
    texture="space-assets/player.png",
    width=70,
    height=70,
    color="#4dabf7",
    z=2,
)


score_text = Text(
    game,
    text="Score: 0",
    x=0,
    y=HEIGHT // 2 - 40,
    font=("Arial", 22, "bold"),
    color="#ffffff",
    z=10,
)


game_over_text = Text(
    game,
    text="",
    x=0,
    y=80,
    font=("Arial", 32, "bold"),
    color="#ffffff",
    z=999,
)


restart_button = Sprite(
    game,
    x=0,
    y=-10,
    width=180,
    height=55,
    color="#2d8cff",
    z=998,
)


restart_text = Text(
    game,
    text="RESTART",
    x=0,
    y=-10,
    font=("Arial", 18, "bold"),
    color="#ffffff",
    z=999,
)


enemies = []
bullets = []


def spawn_enemy():
    if game_over:
        return

    enemy = Sprite(
        game,
        x=random.randint(
            -WIDTH // 2 + 25,
            WIDTH // 2 - 25
        ),
        y=HEIGHT // 2 + 30,
        texture="space-assets/enemy.png",
        width=50,
        height=50,
        color="#00ff00",
        z=1,
    )

    enemies.append(enemy.turn(180))


def spawn_bullet():
    if game_over:
        return

    bullet = Sprite(
        game,
        x=int(player.x),
        y=int(player.y + player.height / 2 + 10),
        width=6,
        height=18,
        color="#ddca84",
        z=1,
    )

    bullets.append(bullet)


def update_score():
    score_text.text = f"Score: {score}"


def end_game():
    global game_over

    game_over = True

    game.stop("player")
    game.stop("game")

    game_over_text.text = "GAME OVER"

    restart_button.show()
    restart_text.show()


def restart_game():
    global score, game_over

    # Remove existing enemies
    for enemy in tuple(enemies):
        game.remove(enemy)

    enemies.clear()

    # Remove existing bullets
    for bullet in tuple(bullets):
        game.remove(bullet)

    bullets.clear()

    # Reset state
    score = 0
    game_over = False

    update_score()

    player.pos(
        0,
        -HEIGHT // 2 + 50
    )

    game_over_text.text = ""

    restart_button.hide()
    restart_text.hide()

    # Start the game loops again
    game.forever(update, "game")
    game.forever(move_player, "player")


def key_down(e):
    if e.key == "space":
        spawn_bullet()


def update(dt):
    global score

    # Move enemies
    for enemy in tuple(enemies):

        enemy.move_by(
            0,
            -ENEMY_SPEED * dt
        )

        if (enemy.y < -HEIGHT // 2 - 50) or enemy.is_touching(player):
            game.remove(enemy)
            enemies.remove(enemy)
            end_game()
            return

    # Move bullets
    for bullet in tuple(bullets):

        bullet.move_by(
            0,
            BULLET_SPEED * dt
        )

        if bullet.y > HEIGHT // 2 + 50:
            game.remove(bullet)
            bullets.remove(bullet)

    # Bullet/enemy collisions
    for bullet in tuple(bullets):

        for enemy in tuple(enemies):

            if bullet.is_touching(enemy):

                game.remove(bullet)
                game.remove(enemy)

                bullets.remove(bullet)
                enemies.remove(enemy)

                score += 1
                update_score()

                break


def move_player(dt):

    if game.key_pressed("left"):
        player.move_by(
            -PLAYER_SPEED * dt,
            0
        )

    if game.key_pressed("right"):
        player.move_by(
            PLAYER_SPEED * dt,
            0
        )

    half_width = player.width / 2

    if player.x < -WIDTH / 2 + half_width:
        player.x = -WIDTH / 2 + half_width

    if player.x > WIDTH / 2 - half_width:
        player.x = WIDTH / 2 - half_width


def restart_click(e):
    restart_game()


# Hide restart UI initially
restart_button.hide()
restart_text.hide()


game.every(
    2,
    spawn_enemy,
    "enemy"
)

game.on(
    event.KEY_DOWN,
    key_down
)

game.on(
    event.CLICK,
    restart_click
)

game.forever(
    update,
    "game"
)

game.forever(
    move_player,
    "player"
)

game.run()