"""Move with WASD/arrows, collect gold coins; P pauses, Escape quits."""
import random
from tuge import Window, Sprite, event

def main():
    win = Window(title="TUGE - Collect coins | WASD / arrows | P: pause")
    player = Sprite(win, texture="turtle", width=45, height=40)
    coin = Sprite(win, texture="circle", color="#FFD166", width=25, height=25)
    score, paused = 0, False
    def place_coin():
        coin.pos(random.randint(-350,350),random.randint(-250,250))

    def update(dt):
        nonlocal score
        dx = int(win.key_pressed("d") or win.key_pressed("right"))-int(win.key_pressed("a") or win.key_pressed("left"))
        dy = int(win.key_pressed("w") or win.key_pressed("up"))-int(win.key_pressed("s") or win.key_pressed("down"))
        speed = 230*dt / (2**.5 if dx and dy else 1)
        player.move_by(dx*speed,dy*speed)
        player.x = max(-377,min(377,player.x))
        player.y = max(-278,min(278,player.y))
        if player.is_touching(coin):
            score += 1
            win.title = f"TUGE - Coins: {score} | WASD / arrows | P: pause"
            player.play_effect("flash",duration=.3)
            place_coin()

    def key(e):
        nonlocal paused
        if e.key == "escape":
            win.close()
        elif e.key == "p":
            paused = not paused
            win.pause() if paused else win.resume()

    place_coin()
    win.forever(update)
    win.on(event.KEY_DOWN,key)
    win.run()

if __name__ == "__main__":
    main()
