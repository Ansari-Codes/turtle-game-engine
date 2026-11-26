"""A moving turtle. Space pauses/resumes; Escape closes."""
import tuge

def main():
    win = tuge.Window(title="TUGE - Hello! Space: pause, Escape: quit")
    player = tuge.Sprite(win, texture="turtle", width=70, height=55)
    paused = False

    def update(dt):
        player.move(130*dt)
        player.turn(75*dt)

    def key(e):
        nonlocal paused
        if e.key == "escape":
            win.close()
        elif e.key == "space":
            paused = not paused
            win.pause() if paused else win.resume()

    player.forever(update, name="movement")
    win.on(tuge.event.KEY_DOWN, key)
    win.run()

if __name__ == "__main__":
    main()
