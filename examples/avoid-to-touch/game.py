
from tuge import Sprite, Text, Window, event
from random import randint, choice, uniform
from pathlib import Path
import math
import sys


# =========================
# Configuration
# =========================

ASSETS = Path(__file__).resolve().parent / "assets"
SOUNDS = ASSETS / "sounds"

game = Window(width=800, height=400, resizable=True)

GAME = True

X = -300
BORDER = 180
GAME_SCALE = 1.0

PLAYER_SPEED = 10
ENEMY_SPEED = 200
SPAWN_INTERVAL = 2

BULLET_SPEED = 560
FIRE_INTERVAL = 0.2

INITIAL_AMMO = 30
MAX_AMMO = 60
ammo = INITIAL_AMMO
INITIAL_LIVES = 3
lives = INITIAL_LIVES
damage_timer = 0

MIN_PLAYER_SIZE = 10
MAX_PLAYER_SIZE = 100
PLAYER_SIZE = 50

SLOW_ENEMY_SPEED = ENEMY_SPEED * 0.55

PERK_INTERVAL = 12
EFFECT_DURATION = 20

SPEED_INCREASE = 2
SPEED_DECREASE = 0.25

SIZE_CHANGE = 10

score = 0

speed_multiplier = 1.0
speed_timer = 0

immortal_timer = 0

player = Sprite(
    game,
    ASSETS / "player.png",
    x=X,
    y=0,
    width=PLAYER_SIZE,
    height=PLAYER_SIZE,
    z=2
)

borders = [
    Sprite(
        game, 'square',
        width=game.width,
        height=6,
        y=game.height // 2,
        color='#2ce7ff',
        z=1
    ),
    Sprite(
        game, 'square',
        width=game.width,
        height=6,
        y=-game.height // 2,
        color='#2ce7ff',
        z=1
    )
]

Enemies = []
Bullets = []
Perks = []
Stars = []


def create_starfield():
    for _ in range(42):
        size = uniform(1.5, 3.5)
        star = Sprite(
            game, "circle",
            x=uniform(-game.width / 2, game.width / 2),
            y=uniform(-game.height / 2, game.height / 2),
            width=size,
            height=size,
            color=choice(["#54708f", "#7d9bb8", "#c1d9ee"]),
            z=-10
        )
        Stars.append({"sprite": star, "speed": uniform(12, 38)})


create_starfield()


# =========================
# HUD
# =========================

score_text = Text(
    game, "Score: 0",
    x=-380, y=170,
    font=("Arial", 15, "bold"),
    color="#ffffff",
    align="left",
    z=10
)

ammo_text = Text(
    game, "Ammo: 20/60",
    x=-380, y=145,
    font=("Arial", 13, "normal"),
    color="#6ffdff",
    align="left",
    z=10
)

size_text = Text(
    game, "Size: 24",
    x=-380, y=122,
    font=("Arial", 13, "normal"),
    color="#ffffff",
    align="left",
    z=10
)

lives_text = Text(
    game, "Lives: 3",
    x=-380, y=76,
    font=("Arial", 13, "bold"),
    color="#ff718a",
    align="left",
    z=10
)

speed_text = Text(
    game, "Speed: 1.0x",
    x=-380, y=99,
    font=("Arial", 13, "normal"),
    color="#ffffff",
    align="left",
    z=10
)

controls_text = Text(
    game, "HOLD LEFT MOUSE TO FIRE   |   SPACE TO RESTART",
    x=0, y=-180,
    font=("Arial", 10, "normal"),
    color="#9bb5ce",
    align="center",
    z=10
)

effect_text = Text(
    game, "",
    x=380, y=170,
    font=("Arial", 13, "bold"),
    color="#ffff00",
    align="right",
    z=10
)

game_over_text = Text(
    game, "",
    x=0, y=0,
    font=("Arial", 32, "bold"),
    color="#ff4444",
    align="center",
    z=20
)

restart_text = Text(
    game, "",
    x=0, y=-42,
    font=("Arial", 15, "bold"),
    color="#ffffff",
    align="center",
    z=20
)

_layout_size = None


def update_layout():
    global X, BORDER, GAME_SCALE, _layout_size

    size = (game.width, game.height)
    if size == _layout_size:
        return

    width, height = size
    old_scale = GAME_SCALE
    GAME_SCALE = max(0.65, min(1.4, min(width / 800, height / 400)))
    scale_ratio = GAME_SCALE / old_scale
    X = -width / 2 + 56 * GAME_SCALE
    borders[0].size(width, 6 * GAME_SCALE)
    borders[0].move_to(0, height / 2)
    borders[1].size(width, 6 * GAME_SCALE)
    borders[1].move_to(0, -height / 2)
    BORDER = max(
        0,
        int(height / 2 - max(
            14 * GAME_SCALE,
            PLAYER_SIZE * GAME_SCALE / 2 + 8 * GAME_SCALE
        ))
    )

    player.size(PLAYER_SIZE * GAME_SCALE, PLAYER_SIZE * GAME_SCALE)
    player.move_to(X, max(-BORDER, min(player.y, BORDER)))

    if scale_ratio != 1:
        for data in Enemies:
            sprite = data["sprite"]
            sprite.size(sprite.width * scale_ratio, sprite.height * scale_ratio)
            data["vx"] *= scale_ratio
            data["vy"] *= scale_ratio
        for data in Bullets:
            sprite = data["sprite"]
            sprite.size(sprite.width * scale_ratio, sprite.height * scale_ratio)
            data["vx"] *= scale_ratio
            data["vy"] *= scale_ratio
        for data in Perks:
            sprite = data["sprite"]
            sprite.size(sprite.width * scale_ratio, sprite.height * scale_ratio)
        for data in Stars:
            star = data["sprite"]
            star.size(star.width * scale_ratio, star.height * scale_ratio)

    left = -width / 2 + 16 * GAME_SCALE
    top = height / 2 - 24 * GAME_SCALE
    score_text.move_to(left, top)
    ammo_text.move_to(left, top - 22 * GAME_SCALE)
    lives_text.move_to(left, top - 44 * GAME_SCALE)
    size_text.move_to(left, top - 66 * GAME_SCALE)
    speed_text.move_to(left, top - 88 * GAME_SCALE)
    effect_text.move_to(width / 2 - 16 * GAME_SCALE, top)
    controls_text.move_to(0, -height / 2 + 15 * GAME_SCALE)
    restart_text.move_to(0, -40 * GAME_SCALE)
    for label, base_size in (
        (score_text, 15), (ammo_text, 13), (lives_text, 13),
        (size_text, 13), (speed_text, 13), (effect_text, 13),
        (controls_text, 10), (restart_text, 15), (game_over_text, 32)
    ):
        label.font = ("Arial", max(9, round(base_size * GAME_SCALE)), "bold")

    for data in Stars:
        star = data["sprite"]
        if star.x < -width / 2 or star.x > width / 2:
            star.x = uniform(-width / 2, width / 2)
        star.y = max(-height / 2 + 8, min(star.y, height / 2 - 8))

    _layout_size = size


update_layout()


def update_hud():
    ammo_text.text = f"Ammo: {ammo}/{MAX_AMMO}"
    size_text.text = f"Size: {PLAYER_SIZE}"
    speed_text.text = f"Speed: {speed_multiplier:.2f}x"
    score_text.text = f"Score: {score}"
    lives_text.text = f"Lives: {lives}"

    effects = []

    if immortal_timer > 0:
        effects.append(f"IMMORTAL: {immortal_timer:.1f}s")

    if speed_timer > 0:
        effects.append(f"SPEED: {speed_timer:.1f}s")

    if damage_timer > 0:
        effects.append(f"SHIELD: {damage_timer:.1f}s")

    effect_text.text = " | ".join(effects)


def play_sfx(name):
    if sys.platform == "win32" and game._root is not None:
        game.play_sound(SOUNDS / f"{name}.wav")


def advance_stars(dt):
    width = game.width
    for data in Stars:
        star = data["sprite"]
        star.move_by(-data["speed"] * GAME_SCALE * dt, 0)
        if star.x < -width / 2 - 4:
            star.move_to(width / 2 + uniform(0, 40), uniform(-BORDER, BORDER))


# =========================
# Player
# =========================

def player_updates(dt):
    global speed_timer, speed_multiplier
    global immortal_timer, damage_timer

    update_layout()
    advance_stars(dt)

    if not GAME:
        return

    mouse_x, mouse_y = game.mouse_position()

    target_y = max(-BORDER, min(mouse_y, BORDER))

    current_speed = PLAYER_SPEED * speed_multiplier

    alpha = 1 - math.exp(-current_speed * dt)

    new_y = player.y + (target_y - player.y) * alpha

    player.move_to(X, new_y)

    # Aim toward mouse
    dx = mouse_x - player.x
    dy = mouse_y - player.y

    player.angle = math.degrees(math.atan2(dy, dx))

    # Temporary effects
    if speed_timer > 0:
        speed_timer = max(0, speed_timer - dt)

        if speed_timer == 0:
            speed_multiplier = 1.0

    if immortal_timer > 0:
        immortal_timer = max(0, immortal_timer - dt)

    if damage_timer > 0:
        damage_timer = max(0, damage_timer - dt)

    update_hud()


# =========================
# Scoring
# =========================

def add_score(points):
    global score

    score += points
    score_text.text = f"Score: {score}"
    score_text.play_effect("shake", duration=0.12, strength=2 * GAME_SCALE)


# =========================
# Enemies
# =========================

def create_enemy():
    enemy_type = choice([1, 1, 1, 2, 2, 3])
    spawn_limit = max(0, int(BORDER - 28 * GAME_SCALE))
    spawn_x = game.width / 2 + 40 * GAME_SCALE

    if enemy_type == 1:
        enemy = Sprite(
            game, ASSETS / "enemy_1.png",
            x=spawn_x,
            y=randint(-spawn_limit, spawn_limit),
            width=38 * GAME_SCALE,
            height=38 * GAME_SCALE,
            z=2
        )

        data = {
            "sprite": enemy,
            "type": 1,
            "vx": -ENEMY_SPEED * GAME_SCALE,
            "vy": 0
        }

    elif enemy_type == 2:
        enemy = Sprite(
            game, ASSETS / "enemy_2.png",
            x=spawn_x,
            y=randint(-spawn_limit, spawn_limit),
            width=44 * GAME_SCALE,
            height=44 * GAME_SCALE,
            z=2
        )

        angle = math.radians(uniform(25, 65))
        direction = choice([-1, 1])

        data = {
            "sprite": enemy,
            "type": 2,
            "vx": -ENEMY_SPEED * GAME_SCALE * math.cos(angle),
            "vy": ENEMY_SPEED * GAME_SCALE * math.sin(angle) * direction
        }

    else:
        enemy = Sprite(
            game, ASSETS / "enemy_3.png",
            x=spawn_x,
            y=randint(-spawn_limit, spawn_limit),
            width=randint(30, 50) * GAME_SCALE,
            height=randint(30, 50) * GAME_SCALE,
            z=2
        )

        data = {
            "sprite": enemy,
            "type": 3,
            "vx": -SLOW_ENEMY_SPEED * GAME_SCALE,
            "vy": 0,
            "resize_timer": uniform(0.3, 5.3)
        }

    Enemies.append(data)


def spawn_enemy():
    if GAME:
        create_enemy()


def advance_enemies(dt):
    global lives, damage_timer

    if not GAME:
        return

    survivors = []

    for data in Enemies:
        enemy = data["sprite"]

        enemy.move_by(
            data["vx"] * dt,
            data["vy"] * dt
        )

        # Enemy type 2: bounce vertically
        if data["type"] == 2:
            limit = max(0, BORDER - enemy.height / 2)
            upper = limit
            lower = -limit

            if enemy.y >= upper:
                enemy.move_to(enemy.x, upper)
                data["vy"] = -abs(data["vy"])

            elif enemy.y <= lower:
                enemy.move_to(enemy.x, lower)
                data["vy"] = abs(data["vy"])

        # Enemy type 3: randomly change size
        elif data["type"] == 3:
            data["resize_timer"] -= dt

            if data["resize_timer"] <= 0:
                __random_size = randint(20, 300)
                enemy.width = __random_size * GAME_SCALE
                enemy.height = __random_size * GAME_SCALE

                data["resize_timer"] = uniform(0.3, 5.3)

        # Player collision
        if (immortal_timer <= 0 and damage_timer <= 0 and
                player.is_touching(enemy)):
            lives -= 1
            damage_timer = 1.4
            player.play_effect("shake", duration=0.45, strength=12 * GAME_SCALE)
            player.play_effect("flash", duration=1.1)
            play_sfx("damage")
            game.remove(enemy)
            update_hud()
            if lives <= 0:
                end_game()
                return
            continue

        if enemy.x < X - 100:
            game.remove(enemy)
        else:
            survivors.append(data)

    Enemies[:] = survivors


# =========================
# Bullets
# =========================

def create_bullet(e=None):
    global ammo

    if not GAME:
        return

    if not game.mouse_down() or ammo <= 0:
        return

    angle = math.radians(player.angle)

    dx = math.cos(angle)
    dy = math.sin(angle)

    bullet = Sprite(
        game, 'square',
        x=int(player.x),
        y=int(player.y),
        width=19 * GAME_SCALE,
        height=8 * GAME_SCALE,
        color="#8efaff",
        z=3
    )

    bullet.angle = player.angle

    Bullets.append({
        "sprite": bullet,
        "vx": dx * BULLET_SPEED * GAME_SCALE,
        "vy": dy * BULLET_SPEED * GAME_SCALE
    })

    ammo -= 1
    player.play_effect("shake", duration=0.08, strength=2 * GAME_SCALE)
    play_sfx("shot")
    update_hud()


def advance_bullets(dt):
    if not GAME:
        return

    surviving_bullets = []
    destroyed_enemies = []

    LEFT = -game.width / 2 - 80 * GAME_SCALE
    RIGHT = game.width / 2 + 80 * GAME_SCALE

    for data in Bullets:
        bullet = data["sprite"]

        bullet.move_by(
            data["vx"] * dt,
            data["vy"] * dt
        )

        # Vertical bouncing
        bullet_limit = max(0, BORDER - bullet.height / 2)
        if bullet.y >= bullet_limit:
            bullet.move_to(bullet.x, bullet_limit)
            data["vy"] = -abs(data["vy"])

        elif bullet.y <= -bullet_limit:
            bullet.move_to(bullet.x, -bullet_limit)
            data["vy"] = abs(data["vy"])

        # Horizontal boundaries
        if bullet.x < LEFT or bullet.x > RIGHT:
            game.remove(bullet)
            continue

        # Enemy collision
        hit_enemy = None

        for enemy_data in Enemies:
            enemy = enemy_data["sprite"]

            if enemy_data in destroyed_enemies:
                continue

            if bullet.is_touching(enemy):
                hit_enemy = enemy_data
                break

        if hit_enemy is not None:
            game.remove(bullet)
            game.remove(hit_enemy["sprite"])

            destroyed_enemies.append(hit_enemy)

            add_score(10)
            play_sfx("hit")
            continue

        surviving_bullets.append(data)

    Bullets[:] = surviving_bullets

    if destroyed_enemies:
        Enemies[:] = [
            enemy for enemy in Enemies
            if enemy not in destroyed_enemies
        ]


# =========================
# Perks
# =========================

def create_perk():
    perk_type = choice([
        "reload",
        "size_up",
        "size_down",
        "speed_up",
        "speed_down",
        "immortal"
    ])

    sprite = Sprite(
        game, ASSETS / f"perk_{perk_type}.png",
        x=game.width / 2 + 40 * GAME_SCALE,
        y=randint(-max(0, BORDER - 40), max(0, BORDER - 40)),
        width=34 * GAME_SCALE,
        height=34 * GAME_SCALE,
        z=2
    )

    Perks.append({
        "sprite": sprite,
        "type": perk_type
    })


def spawn_perk():
    if GAME:
        create_perk()


def apply_perk(perk_type):
    global ammo
    global PLAYER_SIZE
    global speed_multiplier, speed_timer
    global immortal_timer

    if perk_type == "reload":
        ammo = min(MAX_AMMO, ammo + 20)

    elif perk_type == "size_up":
        PLAYER_SIZE = min(
            MAX_PLAYER_SIZE,
            PLAYER_SIZE + SIZE_CHANGE
        )

    elif perk_type == "size_down":
        PLAYER_SIZE = max(
            MIN_PLAYER_SIZE,
            PLAYER_SIZE - SIZE_CHANGE
        )

    elif perk_type == "speed_up":
        speed_multiplier = SPEED_INCREASE
        speed_timer = EFFECT_DURATION

    elif perk_type == "speed_down":
        speed_multiplier = SPEED_DECREASE
        speed_timer = EFFECT_DURATION

    elif perk_type == "immortal":
        immortal_timer = EFFECT_DURATION

    player.width = PLAYER_SIZE * GAME_SCALE
    player.height = PLAYER_SIZE * GAME_SCALE
    player.play_effect("shake", duration=0.25, strength=5 * GAME_SCALE)

    add_score(25)
    play_sfx("pickup")
    update_hud()


def advance_perks(dt):
    if not GAME:
        return

    survivors = []

    for data in Perks:
        perk = data["sprite"]

        perk.move_by(-ENEMY_SPEED * GAME_SCALE * dt, 0)

        if player.is_touching(perk):
            game.remove(perk)
            apply_perk(data["type"])
            continue

        if perk.x < X - 100:
            game.remove(perk)
        else:
            survivors.append(data)

    Perks[:] = survivors


# =========================
# Game state
# =========================

def end_game():
    global GAME

    if not GAME:
        return

    GAME = False

    game_over_text.text = f"GAME OVER\nScore: {score}"
    restart_text.text = "Press SPACE to play again"
    play_sfx("game_over")


def reset_game():
    global GAME, ammo, lives, damage_timer, PLAYER_SIZE, score
    global speed_multiplier, speed_timer, immortal_timer

    for collection in (Enemies, Bullets, Perks):
        for data in collection:
            game.remove(data["sprite"])
        collection.clear()

    GAME = True
    ammo = INITIAL_AMMO
    lives = INITIAL_LIVES
    damage_timer = 0
    PLAYER_SIZE = 38
    score = 0
    speed_multiplier = 1.0
    speed_timer = 0
    immortal_timer = 0

    player.size(PLAYER_SIZE * GAME_SCALE, PLAYER_SIZE * GAME_SCALE)
    player.move_to(X, 0)
    player.angle = 0
    for effect in ("shake", "flash", "ghost"):
        player.stop_effect(effect)
    game_over_text.text = ""
    restart_text.text = ""
    update_hud()
    spawn_enemy()


def handle_keys(e):
    if e.key == "escape":
        game.close()
    elif e.key == "space" and not GAME:
        reset_game()


# =========================
# Start game
# =========================

spawn_enemy()

game.forever(player_updates)

game.every(SPAWN_INTERVAL, spawn_enemy)
game.every(PERK_INTERVAL, spawn_perk)

game.forever(advance_enemies)
game.forever(advance_bullets)
game.forever(advance_perks)

game.every(FIRE_INTERVAL, create_bullet)

game.on(event.KEY_DOWN, handle_keys)

game.run()
