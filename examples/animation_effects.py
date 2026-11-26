"""Animated GIF frames. Click sprites for ghost, shake and flash effects."""
from pathlib import Path
from tuge import Window, Sprite, event

def main():
    win = Window(title="TUGE - Click: left ghost, center shake, right flash")
    assets = Path(__file__).parent/"assets"
    for x, effect in [(-220,"ghost"),(0,"shake"),(220,"flash")]:
        sprite = Sprite(win, x=x, width=90,height=90,name=effect)
        sprite.animate([(assets/"robot1.gif",.3),(assets/"robot2.gif",.15)])
        sprite.on(event.CLICK,lambda e, name=effect: e.target.play_effect(name,duration=2))
        sprite.on(event.MOUSE_ENTER,lambda e: e.target.size(105,105))
        sprite.on(event.MOUSE_LEAVE,lambda e: e.target.size(90,90))
    win.on(event.KEY_DOWN,lambda e: win.close() if e.key=="escape" else None)
    win.run()

if __name__ == "__main__":
    main()
