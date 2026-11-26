import math
import unittest
from pathlib import Path
from types import SimpleNamespace
from tuge import Window, Sprite, Text, event
from tuge.events import EventEmitter

class EngineTests(unittest.TestCase):
    def setUp(self):
        self.win = Window(headless=True)
        self.player = Sprite(self.win)

    def tearDown(self):
        self.win.close()

    def test_transforms(self):
        p=self.player
        p.angle=90
        p.move(20)
        self.assertAlmostEqual(p.y,20)
        p.turn(90)
        self.assertEqual(p.angle,0)
        p.turn_left(45)
        self.assertEqual(p.angle,45)
        p.pos(10,20).move_by(5,-2)
        self.assertEqual(p.pos(),(15,18))
        p.size(50,60)
        self.assertEqual(p.size(),(50,60))

    def test_text_sprite(self):
        label = Text(self.win, "Score: 0", font=("Arial", 20, "bold"), align="left")
        self.assertIsInstance(label, Sprite)
        self.assertEqual(label.text, "Score: 0")
        label.text = "Score: 1"
        label.font = ("Courier", 18, "normal")
        label.align = "right"
        self.assertEqual(label.text, "Score: 1")
        self.assertEqual(label.font, ("Courier", 18, "normal"))
        self.assertEqual(label.align, "right")
        with self.assertRaises(ValueError):
            label.align = "middle"

    def test_distance_direction(self):
        other=Sprite(self.win,x=3,y=4)
        self.assertEqual(self.player.distance_to(other),5)
        self.player.look_at(other)
        self.assertAlmostEqual(self.player.angle,math.degrees(math.atan2(4,3)))
        self.assertEqual(self.player.direction_to_point(0,-2),270)

    def test_collision_boundaries(self):
        other=Sprite(self.win,x=40)
        self.assertTrue(self.player.is_touching(other))
        self.assertTrue(self.player.is_touching(other,"circle"))
        other.x=40.1
        self.assertFalse(self.player.is_touching(other))
        self.assertFalse(self.player.is_touching(other,"circle"))
        with self.assertRaises(ValueError):
            self.player.is_touching(other,"polygon")

    def test_hidden_collision_and_hit(self):
        other=Sprite(self.win)
        other.hide()
        self.assertTrue(other.is_touching(self.player))
        self.assertIs(self.win._hit(0,0),self.player)

    def test_invalid_values(self):
        for value in (0,-1,float('nan'),float('inf')):
            with self.assertRaises(ValueError): self.player.width=value
        with self.assertRaises(ValueError): self.win.every(0,lambda:None)
        with self.assertRaises(ValueError): self.win.step(-1)
        with self.assertRaises(TypeError): self.player.pos(1)
        with self.assertRaises(ValueError): self.player.animate([])
        with self.assertRaises(ValueError): self.player.play_effect("unknown")

    def test_resizable_window_tracks_canvas_dimensions(self):
        window = Window(headless=True, resizable=True)
        try:
            window._on_resize(SimpleNamespace(width=1024, height=768))
            self.assertEqual((window.width, window.height), (1024, 768))
        finally:
            window.close()

    def test_dt_independent_motion(self):
        self.player.forever(lambda dt:self.player.move(100*dt))
        for dt in [.01,.2,.04,.75]: self.win.step(dt)
        self.assertAlmostEqual(self.player.x,100)

    def test_timers_pause(self):
        calls=[]
        self.win.after(1,lambda:calls.append('done'))
        self.win.step(.4)
        self.win.pause(); self.win.step(10)
        self.assertEqual(calls,[])
        self.win.resume(); self.win.step(.6)
        self.assertEqual(calls,['done'])

    def test_scope_and_replacement(self):
        calls=[]
        self.win.every(.1,lambda:calls.append('w'),name='same')
        self.player.every(.1,lambda:calls.append('old'),name='same')
        self.player.every(.1,lambda:calls.append('s'),name='same')
        self.player.stop('same')
        self.win.step(.2)
        self.assertEqual(calls,['w'])

    def test_task_handle_and_coalescing(self):
        calls=[]
        task=self.win.every(.1,lambda:calls.append(1))
        self.win.step(1000)
        self.assertEqual(len(calls),1)
        task.cancel(); self.win.step(1)
        self.assertEqual(len(calls),1)

    def test_new_task_deferred(self):
        calls=[]
        self.win.after(0,lambda:self.win.after(0,lambda:calls.append(1)))
        self.win.step(.1); self.assertEqual(calls,[])
        self.win.step(.1); self.assertEqual(calls,[1])

    def test_remove_cleans_tasks(self):
        self.player.forever(lambda dt:self.fail('removed sprite task ran'))
        self.win.remove(self.player)
        self.win.step(.1)
        self.assertFalse(self.win._scheduler.tasks)
        with self.assertRaises(RuntimeError): self.player.x=20
        with self.assertRaises(ValueError): self.win.add(self.player)

    def test_owner_validation_and_idempotence(self):
        self.win.add(self.player)
        self.assertEqual(len(self.win._sprites),1)
        other=Window(headless=True)
        try:
            with self.assertRaises(ValueError): other.add(self.player)
        finally: other.close()

    def test_clear_and_close(self):
        Sprite(self.win)
        self.win.clear()
        self.assertEqual(self.win._sprites,[])
        self.win.close(); self.win.close()
        with self.assertRaises(RuntimeError): self.win.step(.1)

    def test_once_reentrant(self):
        emitter=EventEmitter(); calls=[]
        def callback(e):
            calls.append(1); emitter._emit('x')
        emitter.once('x',callback)
        emitter._emit('x')
        self.assertEqual(calls,[1])

    def test_off_during_dispatch(self):
        calls=[]
        def second(e): calls.append(2)
        self.win.on(event.UPDATE,lambda e:self.win.off(event.UPDATE,second))
        self.win.on(event.UPDATE,second)
        self.win.step(.1)
        self.assertEqual(calls,[])

    def test_start_update_close(self):
        calls=[]
        for kind in [event.START,event.UPDATE,event.CLOSE]:
            self.win.on(kind,lambda e:calls.append(e.type))
        self.win.step(.1); self.win.step(.2); self.win.close()
        self.assertEqual(calls,['start','update','update','close'])

    def test_close_from_timer(self):
        self.win.after(0,self.win.close)
        self.win.after(0,lambda:self.fail('callback after close'))
        self.win.step(.1)
        self.assertTrue(self.win._closed)

    def test_key_state(self):
        keys=[]
        self.win.on(event.KEY_DOWN,lambda e:keys.append(e.key))
        self.win._key(event.KEY_DOWN,'Left'); self.win._key(event.KEY_DOWN,'Left')
        self.assertTrue(self.win.key_pressed('LEFT'))
        self.assertEqual(keys,['left'])
        self.win._release_keys()
        self.assertFalse(self.win.key_pressed('left'))

    def test_click_requires_same_sprite(self):
        calls=[]
        self.player.on(event.CLICK,lambda e:calls.append((e.target,e.x)))
        self.win._mouse_event(event.MOUSE_DOWN,0,0,1)
        self.win._mouse_event(event.MOUSE_UP,100,0,1)
        self.assertEqual(calls,[])
        self.win._mouse_event(event.MOUSE_DOWN,0,0,1)
        self.win._mouse_event(event.MOUSE_UP,2,0,1)
        self.assertEqual(calls,[(self.player,2)])

    def test_hover_and_layers(self):
        calls=[]
        other=Sprite(self.win,z=2)
        other.on(event.MOUSE_ENTER,lambda e:calls.append('enter'))
        other.on(event.MOUSE_LEAVE,lambda e:calls.append('leave'))
        self.win._mouse_event(event.MOUSE_MOVE,0,0)
        self.win._mouse_event(event.MOUSE_MOVE,100,100)
        self.assertEqual(calls,['enter','leave'])
        self.player.front(); self.assertIs(self.win._hit(0,0),self.player)
        self.player.back(); self.assertIs(self.win._hit(0,0),other)

    def test_animation_controls(self):
        p=self.player
        p.animate([('square',.1),('circle',.2)],loop=False)
        self.win.step(.1); self.assertEqual(p.texture,'circle')
        p.pause_animation(); self.win.step(10)
        self.assertFalse(p.is_animating)
        p.resume_animation(); self.assertTrue(p.is_animating)
        self.win.step(.2); self.assertFalse(p.is_animating)
        self.assertEqual(p.texture,'circle')
        p.stop_animation(); self.assertIsNone(p._animation)

    def test_animation_global_interval_and_large_dt(self):
        self.player.animate([('square',.8),('circle',.9)],interval=.1)
        self.win.step(100.15)
        self.assertEqual(self.player.texture,'circle')

    def test_effects_do_not_mutate_state(self):
        p=self.player
        p.pos(3,4).hide()
        for effect in ['ghost','shake','flash']: p.play_effect(effect,duration=.2)
        self.win.step(.1)
        self.assertEqual(p.pos(),(3,4)); self.assertFalse(p.visible)
        self.win.step(.1); self.assertFalse(p._effects)

    def test_file_assets(self):
        image=Path(__file__).parents[1]/'examples'/'assets'/'robot1.gif'
        self.player.texture=image
        source=self.win._load_texture(image)
        self.assertIs(source,self.win._load_texture(image))
        with self.assertRaises(FileNotFoundError): self.player.texture='missing.gif'

if __name__=='__main__':
    unittest.main()
