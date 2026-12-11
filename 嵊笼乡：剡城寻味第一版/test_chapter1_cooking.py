"""Reproducible desktop chapter-one smoke test; requires a graphical Tk session.
Run: python test_chapter1_cooking.py
No story assets are loaded. Uses real ScaledCanvas and the production factory.
"""
import json
import math
import tkinter as tk

from engine import CookingStepMiniGame, ScaledCanvas
from chapter1_cooking import derive_buns


class TestApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.geometry('1280x720')
        self.canvas = ScaledCanvas(self.root, 1280, 720)
        self.canvas.pack(fill='both', expand=True)
        self.root.update()
        self.canvas.refresh_viewport()
        self.state = {'craft': 0, 'assist_mode': True}
        self.mode = 'minigame'
        self.calls = []

    def font(self, size, weight='normal'):
        return ('Microsoft YaHei', size, weight)

    display_font = font

    def cancel_jobs(self):
        pass

    def clear_canvas(self):
        self.canvas.delete('all')
        self.canvas.refresh_viewport()

    def draw_button(self, x, y, w, h, label, command, **options):
        self.canvas.create_rectangle(x, y, x+w, y+h, fill='#334433')
        self.canvas.create_text(x+w/2, y+h/2, text=label)

    def apply_minigame_result(self, node, quality, average, scores, replay=False):
        self.calls.append((node['game_config']['step'], quality))

    def replay_minigame(self):
        pass

    def goto(self, node):
        self.mode = 'story'


def run():
    app = TestApp()
    checks = []

    def game(step):
        g = CookingStepMiniGame(app, {'game_config': {'step': step}, 'next': 'fallback',
            'quality_routes': {'惊艳': {'next': 'excellent'}}})
        app.mini_game = g
        g.start()
        return g

    def hold(g, x, y, seconds):
        g._down(g._synthetic(x, y))
        g._update(seconds)
        g._up()

    def tap(g, x, y):
        hold(g, x, y, .06)

    def tool(g, kind):
        box = g._tools()[kind]
        tap(g, box[0]+box[2]/2, box[1]+box[3]/2)

    def loop(g, turns, radius=100, direction=1):
        angle = .7
        g._down(g._synthetic(g.cx+math.cos(angle)*radius, g.cy+math.sin(angle)*radius))
        steps = math.ceil(turns*100)
        for i in range(1, steps+1):
            g._update(.025)
            a = angle+direction*i/steps*turns*math.tau
            g._move(g._synthetic(g.cx+math.cos(a)*radius, g.cy+math.sin(a)*radius))
        g._up()

    try:
        g = game('knead')
        for _ in range(5):
            tool(g, 'water')
        for _ in range(3):
            hold(g, g.cx, g.cy, .7)
        assert abs(g.metrics['batch']['doughBalance']) < 1e-6
        assert g.metrics['batch']['doughSmooth'] == 1
        g._finish_if_ready()
        assert g.result_quality == '惊艳' and g.result_next == 'excellent'
        assert g.job is None
        g.stop()
        assert not g.bindings
        checks.append('knead + route + stop cleanup')

        g = game('filling')
        for _ in range(6):
            tool(g, 'soy')
            tool(g, 'wine')
        loop(g, 1)
        before = g.metrics['batch']['fillingBind']
        loop(g, .5, direction=-1)
        assert g.metrics['batch']['fillingBind'] < before
        loop(g, 2.2)
        g._finish_if_ready()
        assert g.result_quality == '惊艳'
        checks.append('ingredient tap + reverse recovery')

        g = game('wrapper')
        for _ in range(8):
            g._down(g._synthetic(g.cx+g.radius*.85, g.cy))
            g._update(.4)
            g._move(g._synthetic(g.cx+g.radius*1.20, g.cy))
            g._up()
        g._finish_if_ready()
        assert g.result_quality == '惊艳'
        checks.append('eight radial wrapper sectors')

        g = game('pleat')
        tap(g, g.cx, g.cy) if g.art else tool(g, 'fill')
        loop(g, 1.02, radius=g.radius)
        assert g.local['pleats'] == 22
        hold(g, g.cx, g.cy, .6)
        assert g.result_quality == '惊艳'
        checks.append('one fixed ring creates 22 pleats + seal')

        g = game('steam')
        for _ in range(330):
            g._update(.05)
        assert g.local['cooked'] == 1 and not g.local['revealed']
        hold(g, g.cx, g.cy, .1)
        for _ in range(45):
            g._update(.05)
        g.local['tasted'] = True
        g._draw()
        g._finish_if_ready()
        assert g.done and len(g.metrics['buns']) == 6
        assert not any(b['collapsed'] for b in g.metrics['buns'])
        checks.append('steam + reveal + six undamaged buns')
        assert all(k in app.state['craft_metrics'] for k in ('knead', 'filling', 'wrapper', 'pleat', 'steam'))
        json.dumps(app.state['craft_metrics'])
        checks.append('per-step metrics JSON persistence')

        g = game('wrapper')
        g._down(g._synthetic(g.cx+g.radius*.85, g.cy))
        g._update(.5)
        g._move(g._synthetic(g.cx+g.radius*1.60, g.cy))
        g._up()
        assert g.metrics['hero']['wrapperHoles']
        g._patch()
        assert all(h['patched'] for h in g.metrics['hero']['wrapperHoles'])
        sectors = g.local['sectors']
        g.render_stage()
        assert g.local['sectors'] == sectors
        g.stop()
        assert not g.bindings and g.job is None
        checks.append('patch hole + resize preserves + stop cleanup')

        g = game('filling')
        g._dose('soy', 1)
        tool(g, 'meat')
        assert abs(g.metrics['batch']['soyDose']-.8) < 1e-6
        box = g._tools()['soy']
        g._down(g._synthetic(box[0]+box[2]/2, box[1]+box[3]/2))
        g._update(.5)
        dose = g.metrics['batch']['soyDose']
        g._pause()
        g._update(0)
        assert g.pointer_input is None and g.metrics['batch']['soyDose'] == dose
        g.stop()
        checks.append('dilution + cancellation stops continuous pour')

        g = game('pleat')
        tap(g, g.cx, g.cy) if g.art else tool(g, 'fill')
        tap(g, 640, 651) if g.art else tool(g, 'mode')
        for _ in range(6):
            tap(g, g.cx+g.radius, g.cy)
        assert g.local['pleats'] == 22 and all(g.metrics['hero']['pleatClosed'])
        g.stop()
        checks.append('six tap segments exactly 22')

        g = game('steam')
        if g.art:
            event = tk.Event()
            event.keysym = 'Return'
            closers = (
                lambda: g._down(g._synthetic(640, 629)),
                lambda: g._key(event),
                g.action,
            )
            for close in closers:
                g._down(g._synthetic(1113, 85))
                assert g.reading_open
                before = g.local['cooked']
                g._pause()
                assert g.paused
                close()
                assert not g.reading_open and not g.paused
                g._update(.05)
                assert g.local['cooked'] > before
            checks.append('all three notebook close paths resume after focus loss')
        g.stop()
        print(json.dumps({'passed': True, 'checks': checks}, ensure_ascii=False, indent=2))
    finally:
        app.root.destroy()


if __name__ == '__main__':
    run()
