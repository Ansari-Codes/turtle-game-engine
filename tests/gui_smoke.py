"""Hidden real Tk/Turtle integration check. Run from the project root."""
from pathlib import Path
from tuge import Window, Sprite, event

def main():
    win=Window(400,300,visible=False)
    try:
        p=Sprite(win,texture='turtle',width=50,height=40)
        q=Sprite(win,x=60,z=10)
        win.step(.01)
        assert win._canvas.type(p._turtle.turtle._item)=='image'
        assert win._canvas.coords(p._turtle.turtle._item)==[0.0,0.0]
        p.pos(10,20); p.angle=45
        p.play_effect('ghost'); win.step(.01)
        assert win._canvas.coords(p._turtle.turtle._item)==[10.0,-20.0]
        assert p._photo.width()>p.width
        p.stop_effect('ghost')
        assets=Path(__file__).parents[1]/'examples'/'assets'
        p.animate([assets/'robot1.gif',assets/'robot2.gif'],interval=.05)
        win.step(.05)
        assert p.texture==assets/'robot2.gif'
        p.hide(); win.step(.01); p.show(); win.step(.01)
        p.front(); win.step(.01)
        items=win._canvas.find_all()
        assert items.index(p._turtle.turtle._item)>items.index(q._turtle.turtle._item)
        win.remove(q)
        assert len(win._screen.turtles())==1
        win.after(.08,win.close)
        win.run()
        assert win._closed
    finally:
        win.close()
    # Verify a new window works after the previous one has closed.
    win=Window(200,150,visible=False)
    Sprite(win)
    win.step(.01)
    win.close()
    print('Tk/Turtle smoke test passed')

if __name__=='__main__':
    main()
