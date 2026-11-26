"""Click the target; timers change its color and stop its movement."""
from tuge import Window, Sprite, event

def main():
    win = Window(title="TUGE - Click target | Movement stops after 8 seconds")
    target = Sprite(win,texture="triangle",width=70,height=70)
    target.forever(lambda dt: target.turn(90*dt),name="spin")
    target.every(1,lambda: setattr(target,"color","#FFD166" if target.color=="#55DDE0" else "#55DDE0"),name="color")
    target.after(8,lambda: target.stop("spin"))
    target.once(event.CLICK,lambda e: print("First click!"))
    target.on(event.CLICK,lambda e: print(f"Clicked at ({e.x:.0f}, {e.y:.0f})"))
    win.on(event.KEY_DOWN,lambda e: win.close() if e.key=="escape" else None)
    win.run()

if __name__ == "__main__":
    main()
