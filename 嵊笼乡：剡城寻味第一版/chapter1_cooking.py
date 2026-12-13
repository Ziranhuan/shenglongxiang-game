"""Chapter-one tactile cooking games, independent of the desktop story engine.

The factory avoids a circular import.  All drawing uses the engine's logical
ScaledCanvas coordinates; only pointer input is converted back from pixels.
craft_metrics is JSON-safe and contains actual material state, never scores
masquerading as ingredient data.  No new third-party dependency is required.
"""
from __future__ import annotations

import copy
import math
import random
import time
from pathlib import Path

try:
    from PIL import Image, ImageTk
    from native_cooking_art import CookingArt
except ImportError:
    CookingArt = None

TAU = math.tau
P = {'ink': '#1f2421', 'paper': '#f3ebd8', 'bamboo': '#6f8f72',
     'red': '#b84738', 'gold': '#d1a44e', 'wood': '#454c36'}


def clamp(value, low=0.0, high=1.0):
    return max(low, min(high, value))


def mix(a, b, value):
    value = clamp(value)
    aa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    bb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join('%02x' % round(x + (y - x) * value) for x, y in zip(aa, bb))


def fresh_metrics():
    return {'v': 1, 'seed': 2206, 'bunCount': 6, 'heroIndex': 0,
            'batch': {'doughBalance': -0.35, 'doughSmooth': 0.0,
                      'soyDose': 0.0, 'wineDose': 0.0, 'fillingBind': 0.0,
                      'steamWarmRatio': 0.0, 'steamLowSeconds': 0.0,
                      'steamHeatStress': 0.0},
            'hero': {'wrapperEdge': [1.0] * 8, 'wrapperHoles': [],
                     'pleatClosed': [0] * 22, 'pleatEvenness': 0.0, 'seal': 0.0},
            'events': [], 'steps': {}, 'cultureSeen': []}


def derive_buns(metrics):
    """Deterministic six-bun rendering inputs; only hero inherits local damage."""
    basket = metrics.get('basketState') or metrics.get('steam', {}).get('basketState', {})
    if basket.get('v') == 3 and len(basket.get('buns', [])) == 6:
        return [{**copy.deepcopy(bun), 'index': index, 'hero': index == 0,
                 'steamLift': 1 - .12 * bun.get('lowRatio', 0),
                 'fillingColor': basket['fillingColor'],
                 'fillingLoose': basket['fillingLoose'],
                 'freeLiquid': basket['freeLiquid'],
                 'wrapperBroken': basket['wrapperBroken'] if index == 0 else False,
                 'pleatMissingCount': basket['pleatMissingCount'] if index == 0 else 0}
                for index, bun in enumerate(basket['buns'])]
    batch = metrics.get('batch', {})
    hero = metrics.get('hero', {})
    holes = [h for h in hero.get('wrapperHoles', []) if not h.get('patched')]
    missing = hero.get('pleatClosed', [1] * 22).count(0)
    weak = max(clamp(sum(h.get('size', 0) for h in holes) / .12), clamp(missing / 3))
    heat = batch.get('steamHeatStress', 0)
    risks = [heat * (.65 + .25 * (weak if i == 0 else 0) + .10 * max(batch.get('doughBalance', 0), 0)) for i in range(6)]
    collapsed = sorted((i for i in range(6) if risks[i] >= .55), key=lambda i: (-risks[i], i))[:2]
    return [{'index': i, 'hero': i == 0, 'collapsed': i in collapsed,
             'collapseAmount': clamp((risks[i] - .55) / .45, .20, .70) if i in collapsed else 0,
             'fillingColor': mix('#cf8e7b', '#855d4b', batch.get('soyDose', .5) / .9),
             'fillingLoose': 1 - batch.get('fillingBind', 0),
             'steamLift': .84 + .16 * clamp(batch.get('steamWarmRatio', 0) / .75),
             'wrapperBroken': bool(holes) if i == 0 else False,
             'pleatMissingCount': missing if i == 0 else 0,
             'freeLiquid': clamp((batch.get('wineDose', 0) - .65) / .55)} for i in range(6)]


def build_cooking_class(MiniGame, WIDTH, HEIGHT, UI):
    class CookingStepMiniGame(MiniGame):
        """One persistent tactile process per story node, never a timed QTE."""
        SPECS = {
            'knead': ('和面 · 感受面的脾气', ('水粉', '回弹', '成团'), '收好面团'),
            'filling': ('调馅 · 顺着一个方向', ('酱香', '酒香', '上劲'), '收好这碗馅'),
            'wrapper': ('制皮 · 中间留骨边上留路', ('薄边', '留骨', '补皮'), '放下擀面杖'),
            'pleat': ('包馅 · 一圈收廿二褶', ('合边', '均匀', '收口'), '收好这只包子'),
            'steam': ('蒸制 · 火候急不得', ('稳汽', '熟制', '开笼'), '端上这一笼'),
        }
        CULTURE = {
            'knead': '手账夹着一张金庭旧照：王羲之晚年曾在嵊州金庭隐居。',
            'filling': '窗外传来唱腔：越剧从嵊州乡间的落地唱书发展而来。',
            'wrapper': '缺页边还留着“留一块”：老面是上一回发好的面里留下的引子。',
            'pleat': '老食单画着一束细面：相传溪滩榨面是孝子为病中的母亲琢磨的。',
            'steam': '水珠沿篾纹滑下：竹编靠手上传习，师徒、工坊里都能学。',
        }
        TAG = 'chapter1_cooking_dynamic'

        def __init__(self, app, node):
            super().__init__(app, node)
            config = node.get('game_config', {})
            self.step = config.get('step', 'knead')
            if self.step not in self.SPECS:
                raise ValueError('Unknown cooking step: %s' % self.step)
            title, stages, button = self.SPECS[self.step]
            self.TITLE = config.get('title', title)
            self.STAGE_NAMES = stages
            self.SCORE_LABELS = stages
            self.RESULT_TITLE = config.get('result_title', '这 道 工 序 完 成')
            self.RESULT_BUTTON = config.get('button', button)
            self.RESULT_LINES = {'惊艳': '这一步做好了，看看接下来怎么做。',
                                 '合格': '这一步已经做稳，继续往下试试。',
                                 '普通': '这一步还不太熟，先接着往下做。'}
            self.RESULT_LINES.update(config.get('result_lines', {}))
            self.metrics = app.state.setdefault('craft_metrics', fresh_metrics())
            defaults = fresh_metrics()
            for key, value in defaults.items():
                self.metrics.setdefault(key, copy.deepcopy(value))
            for key in ('batch', 'hero'):
                for field, value in defaults[key].items():
                    self.metrics[key].setdefault(field, copy.deepcopy(value))
            # Restore an unfinished node, but replaying a completed step starts a new attempt.
            saved = self.metrics['steps'].get(self.step, {})
            self.local = copy.deepcopy(saved.get('runtime', {})) if not saved.get('complete') else {}
            values = {'elapsed': 0.0, 'presses': [], 'turns': 0.0, 'swirl': 0.0,
                      'swirlVelocity': 0.0, 'displayBind': 0.0, 'bowlSquash': 0.0,
                      'sectors': 0, 'rotation': 0.0, 'pleats': 0, 'cursor': 0.0,
                      'frontier': 0.0, 'startAngle': None, 'pleatQ': [],
                      'pleatPulse': [0.0] * 22,
                      'tapMode': False, 'tapStage': 0, 'filled': False,
                      'fire': .55, 'steam': .25, 'cooked': 0.0, 'warm': 0.0,
                      'steamTime': 0.0, 'hotRun': 0.0, 'hotSeconds': 0.0,
                      'lowSeconds': 0.0, 'revealed': False, 'revealTime': 0.0,
                      'tasted': False, 'cultureTime': None, 'hasInput': False}
            for key, value in values.items():
                self.local.setdefault(key, value)
            if saved.get('complete'):
                if self.step == 'knead':
                    self.metrics['batch'].update(doughBalance=-.35, doughSmooth=0.0)
                elif self.step == 'filling':
                    self.metrics['batch'].update(soyDose=0.0, wineDose=0.0, fillingBind=0.0)
                elif self.step == 'wrapper':
                    self.metrics['hero'].update(wrapperEdge=[1.0] * 8, wrapperHoles=[])
                elif self.step == 'pleat':
                    self.metrics['hero'].update(pleatClosed=[0] * 22, pleatEvenness=0.0, seal=0.0)
                else:
                    self.metrics['batch'].update(steamWarmRatio=0.0, steamLowSeconds=0.0, steamHeatStress=0.0)
            self.bindings = []
            self.active = False
            self.paused = False
            self.pointer_input = None
            self.sample = None
            self.reverse_time = self.reverse_angle = self.reverse_penalty = 0.0
            self.frame_at = time.perf_counter()
            self.persist_at = 0.0
            self.feedback = ''
            self.feedback_until = 0.0
            self.bounce = 0.0
            self.particles = []
            self.rng = random.Random(2206)
            self.art = getattr(app, '_cooking_art', None)
            if self.art is None and CookingArt:
                self.art = CookingArt(Path(__file__).parent / 'assets')
                app._cooking_art = self.art
            self._art_photo = None
            self._art_item = None
            self.reading_open = False
            self.cx, self.cy, self.radius = (640.0, 326.0, 136.0) if self.art else (640.0, 350.0, 160.0)

        @property
        def tolerance(self):
            return clamp(self.craft_bonus / 100.0) * .06

        def start(self):
            self.app.mode = 'minigame'
            self.app.cancel_jobs()
            self.active = True
            self.render_stage()

        def _bind(self, widget, event, callback):
            token = widget.bind(event, callback, add='+')
            self.bindings.append((widget, event, token))

        def _bind_inputs(self):
            if self.bindings:
                return
            c = self.app.canvas
            self._bind(c, '<ButtonPress-1>', self._down)
            self._bind(c, '<B1-Motion>', self._move)
            self._bind(c, '<ButtonRelease-1>', self._up)
            self._bind(c, '<FocusOut>', self._pause)
            self._bind(c, '<FocusIn>', self._resume)
            self._bind(c, '<Configure>', self._cancel_input)
            self._bind(c, '<KeyPress>', self._key)
            self._bind(c, '<KeyRelease>', self._key_up)

        def stop(self):
            self.active = False
            self._cancel_input()
            if self.job is not None:
                try:
                    self.app.root.after_cancel(self.job)
                except Exception:
                    pass
                self.job = None
            for widget, event, token in self.bindings:
                try:
                    widget.unbind(event, token)
                except Exception:
                    pass
            self.bindings.clear()
            self._persist()

        def _persist(self):
            self.metrics['steps'][self.step] = {
                'complete': bool(self.done), 'runtime': copy.deepcopy(self.local),
                'quality': self.result_quality if self.done else '',
            }
            fields = {
                'knead': ('batch', ('doughBalance', 'doughSmooth')),
                'filling': ('batch', ('soyDose', 'wineDose', 'fillingBind')),
                'wrapper': ('hero', ('wrapperEdge', 'wrapperHoles')),
                'pleat': ('hero', ('pleatClosed', 'pleatEvenness', 'seal')),
                'steam': ('batch', ('steamWarmRatio', 'steamLowSeconds', 'steamHeatStress')),
            }
            for step, (source, names) in fields.items():
                self.metrics[step] = {name: copy.deepcopy(self.metrics[source][name]) for name in names}
            self.app.state['craft_metrics'] = self.metrics

        def _xy(self, event):
            c = self.app.canvas
            scale = max(.001, getattr(c, 'scale_factor', 1.0))
            return ((event.x - getattr(c, 'offset_x', 0)) / scale,
                    (event.y - getattr(c, 'offset_y', 0)) / scale)

        def _pause(self, _event=None):
            self._cancel_input()
            self.paused = True

        def _resume(self, _event=None):
            self.paused = False
            self.frame_at = time.perf_counter()

        def _close_reading(self):
            self.reading_open = False
            self.app.canvas.focus_set()
            self._resume()
            self._draw_art(result=self.done)

        def _cancel_input(self, _event=None):
            self.pointer_input = None
            self.sample = None
            self.reverse_time = self.reverse_angle = self.reverse_penalty = 0.0
            self.frame_at = time.perf_counter()
            self._persist()

        def _say(self, text, seconds=3.0):
            self.feedback = text
            self.feedback_until = self.local['elapsed'] + seconds

        def _event(self, kind, corrected=False):
            self.metrics['events'].append({'step': self.step, 'type': kind,
                                           'corrected': corrected})

        def _spark(self, x, y, color=P['paper'], count=8):
            for _ in range(count):
                if len(self.particles) < 60:
                    self.particles.append([x, y, self.rng.uniform(-60, 60),
                                           self.rng.uniform(-75, -20), .6, color])

        def render_stage(self):
            if self.done:
                return
            self.active = True
            self._cancel_input()  # resize cancels an unfinished gesture, never material state
            self.app.clear_canvas()
            c = self.app.canvas
            self._art_item = None
            if self.art:
                self._bind_inputs()
                c.configure(cursor='hand2')
                c.focus_set()
                self.frame_at = time.perf_counter()
                self._draw()
                if self.job is None:
                    self.job = self.app.root.after(33, self._tick)
                return
            c.create_rectangle(0, 0, WIDTH, HEIGHT, fill=P['ink'], outline='')
            c.create_rectangle(58, 130, WIDTH - 58, 560, fill=P['wood'], outline='#667153')
            for y in range(146, 560, 31):
                c.create_line(60, y, WIDTH - 60, y - 3, fill='#51573e', width=1)
            c.create_text(72, 47, anchor='w', text=self.TITLE, fill=P['paper'], font=self.app.display_font(26, 'bold'))
            c.create_text(74, 90, anchor='w', text=self.node.get('order_label', '第一章 · 第一笼包子'), fill=P['gold'], font=self.app.font(13))
            c.create_text(1200, 49, anchor='e', text='不计时催促 · 做歪也能继续', fill='#c6cbb6', font=self.app.font(12))
            self._bind_inputs()
            try:
                c.focus_set()
            except Exception:
                pass
            self.frame_at = time.perf_counter()
            self._draw()
            if self.job is None:
                self.job = self.app.root.after(33, self._tick)

        def _text(self, x, y, text, size=15, fill=None, **options):
            return self.app.canvas.create_text(x, y, text=text, fill=fill or P['paper'],
                                               font=self.app.font(size), tags=self.TAG, **options)

        def _oval(self, x, y, rx, ry, fill, outline='', width=1):
            return self.app.canvas.create_oval(x-rx, y-ry, x+rx, y+ry, fill=fill,
                                               outline=outline, width=width, tags=self.TAG)

        def _button(self, box, label, active=True):
            x, y, w, h = box
            self.app.canvas.create_rectangle(x, y, x+w, y+h, fill='#29352a', outline=P['gold'] if active else '#65705b', width=1, tags=self.TAG)
            self._text(x+w/2, y+h/2, label, 14)

        @staticmethod
        def _inside(x, y, box):
            xx, yy, w, h = box
            return xx <= x <= xx+w and yy <= y <= yy+h

        def _art_controls(self):
            """Shared drawing/hit boxes; visual size and input can never drift."""
            if self.done:
                return [
                    {'kind': 'replay', 'label': '再试一次', 'box': (444, 630, 150, 42), 'primary': False},
                    {'kind': 'continue', 'label': self.RESULT_BUTTON, 'box': (610, 630, 226, 42), 'primary': True},
                ]
            items = []
            if self.step == 'knead':
                items = [('tap_water', '添一点水'), ('tap_flour', '补一点面'), ('assist', '按压面团')]
                if len(self.local['presses']) >= 3:
                    items[-1] = ('finish', '收好面团')
            elif self.step == 'filling':
                items = [('tap_soy', '酱油一滴'), ('tap_wine', '料酒一滴'), ('meat', '添一勺肉'), ('assist', '顺手搅一段')]
                if self.local['turns'] >= 3:
                    items[-1] = ('finish', '收好馅料')
            elif self.step == 'wrapper':
                items = [('assist', '轻推一下')]
                if any(not h['patched'] for h in self.metrics['hero']['wrapperHoles']):
                    items.append(('patch', '贴补这处小洞'))
                if self.local['sectors'] >= 8:
                    items = [i for i in items if i[0] != 'assist'] + [('finish', '收好这张皮')]
            elif self.step == 'pleat':
                if not self.local['filled']:
                    items = [('fill', '落一勺馅')]
                elif self.local['pleats'] < 22:
                    if self.local['tapMode']:
                        items = [('assist', '捏起下一段')]
                    elif not self.local['pleats']:
                        items = [('mode', '改为六段点捏')]
                else:
                    if 0 in self.metrics['hero']['pleatClosed']:
                        items.append(('patch', '补合这一处'))
                    items.append(('seal_assist', '拧好封口'))
            elif not self.local['revealed']:
                items = [('less', '收小火'), ('more', '添一点火')]
                if self.local['cooked'] >= 1:
                    items.append(('open_lid', '揭开竹盖'))
            elif self.local['revealTime'] >= 1.5:
                items = [('finish', '收下这一笼')] if self.local['tasted'] else [('taste', '尝一口')]
            widths = [max(104, len(label) * 16 + 32) for _, label in items]
            x = (1280 - sum(widths) - max(0, len(items)-1)*10) / 2
            controls = []
            for (kind, label), w in zip(items, widths):
                controls.append({'kind': kind, 'label': label, 'box': (x, 630, w, 42), 'primary': True})
                x += w + 10
            return controls

        def _tools(self):
            if self.art:
                def tool(x, y=474):
                    return (x-56, y-58, 112, 110)
                if self.step == 'knead':
                    return {'water': tool(378), 'flour': tool(902)}
                if self.step == 'filling':
                    return {'soy': tool(378), 'wine': tool(902), 'meat': tool(640)}
                if self.step == 'wrapper':
                    return {'patch': tool(902)} if any(not h['patched'] for h in self.metrics['hero']['wrapperHoles']) else {}
                if self.step == 'pleat':
                    return {}
                return {'less': (334, 448, 88, 52), 'more': (858, 448, 88, 52), 'fire': (430, 456, 420, 38)} if not self.local['revealed'] else {}
            if self.step == 'knead':
                return {'water': (170, 255, 145, 90), 'flour': (950, 255, 145, 90), 'finish': (525, 490, 230, 48)}
            if self.step == 'filling':
                return {'soy': (980, 190, 125, 105), 'wine': (980, 350, 125, 105), 'meat': (170, 370, 145, 78), 'finish': (525, 500, 230, 44)}
            if self.step == 'wrapper':
                return {'patch': (950, 275, 170, 70), 'finish': (525, 490, 230, 48)}
            if self.step == 'pleat':
                return {'mode': (970, 200, 175, 50), 'fill': (970, 300, 175, 60), 'patch': (970, 380, 175, 60)}
            return {'less': (390, 480, 100, 48), 'more': (790, 480, 100, 48), 'fire': (510, 480, 260, 48), 'taste': (970, 350, 175, 55), 'finish': (970, 430, 175, 55)}

        def _hit(self, x, y):
            if self.art:
                if self._inside(x, y, (1062, 66, 102, 38)):
                    return 'notebook'
                for control in self._art_controls():
                    if self._inside(x, y, control['box']):
                        return control['kind']
                if self.done:
                    return None
            for key, box in self._tools().items():
                if self._inside(x, y, box):
                    return key
            radius = math.hypot(x-self.cx, y-self.cy)
            if self.step == 'knead' and radius < self.radius:
                return 'press'
            if self.step == 'filling' and radius < self.radius*.95:
                return 'stir'
            if self.step == 'wrapper' and self.radius*.55 <= radius <= self.radius*1.10:
                return 'roll'
            if self.step == 'pleat':
                if self.art and not self.local['filled']:
                    return 'fill' if radius < self.radius else None
                if self.local['pleats'] >= 22 and radius < 65:
                    return 'seal'
                if .5*self.radius <= radius <= 1.5*self.radius:
                    return 'ring'
            if self.step == 'steam' and radius < self.radius*1.1:
                return 'lid' if not self.local['revealed'] else 'bun'
            return None

        def _down(self, event):
            if self.app.mode != 'minigame':
                return
            x, y = self._xy(event)
            if self.art and self.reading_open:
                if self._inside(x, y, (530, 608, 220, 42)):
                    self._close_reading()
                return 'break'
            if not self.active and not (self.art and self.done and self.result_ready):
                return
            kind = self._hit(x, y)
            if self.art and kind == 'notebook':
                self._cancel_input()
                self.reading_open = True
                self._draw_art(result=self.done)
                return 'break'
            if self.done:
                if kind == 'replay':
                    self.stop()
                    self.app.replay_minigame()
                elif kind == 'continue':
                    self.continue_story()
                return 'break'
            if kind == 'assist':
                self.action()
                return 'break'
            if kind == 'seal_assist':
                self.metrics['hero']['seal'] = 1.0
                self.finish()
                return 'break'
            if kind == 'open_lid':
                if self.local['cooked'] >= 1:
                    self.local['revealed'] = True
                    self._say(self._bun_comment(), 5)
                    self._persist()
                return 'break'
            if kind and kind.startswith('tap_'):
                self._dose(kind[4:], .07 if self.step == 'knead' else .08)
                return 'break'
            if not kind:
                return 'break'
            self.paused = False
            self.local['hasInput'] = True
            self.pointer_input = {'kind': kind, 'x': x, 'y': y, 'sx': x, 'sy': y,
                                  'at': self.local['elapsed'], 'held': False, 'maxd': 0.0,
                                  'angle': math.atan2(y-self.cy, x-self.cx)}
            self.sample = None
            if kind in ('water', 'flour', 'soy', 'wine'):
                pass
            elif kind == 'meat':
                self.metrics['batch']['soyDose'] *= .8
                self.metrics['batch']['wineDose'] *= .8
                self.metrics['batch']['fillingBind'] *= .94
                self._event('addFilling', True)
                self._say('添过肉了，调料不够还可以再加。')
                self._spark(self.cx, self.cy, '#cc9b83', 15)
            elif kind == 'patch':
                self._patch()
            elif kind == 'fill' and self.step == 'pleat':
                self.local['filled'] = True
                self._say('馅放好了，沿着皮边开始捏褶。')
            elif kind == 'mode' and not self.local['pleats']:
                self.local['tapMode'] = not self.local['tapMode']
            elif kind == 'ring':
                if not self.local['filled']:
                    self._say('先点勺子，把馅放进来。')
                    self.pointer_input = None
                elif self.local['tapMode']:
                    self._tap_pleat()
                else:
                    current = math.atan2(y-self.cy, x-self.cx)
                    if self.local['startAngle'] is None:
                        self.local['startAngle'] = current
                    expected = self.local['startAngle'] + self.local['frontier']
                    if abs(math.atan2(math.sin(current-expected), math.cos(current-expected))) > .48:
                        self._say('从金色短弧接上，慢慢来。')
                        self.pointer_input = None
                    else:
                        self.local['cursor'] = self.local['frontier']
                        self._circle_sample(x, y)
            elif kind == 'stir':
                self._circle_sample(x, y)
            elif kind == 'less':
                self.local['fire'] = clamp(self.local['fire']-.1, .25, .95)
            elif kind == 'more':
                self.local['fire'] = clamp(self.local['fire']+.1, .25, .95)
            elif kind == 'fire':
                self._fire_to(x)
            elif kind == 'taste':
                if self.local['revealed']:
                    self.local['tasted'] = True
            elif kind == 'finish':
                self._finish_if_ready()
            elif kind == 'bun' and self.local['revealed']:
                self.local['tasted'] = True
            return 'break'

        def _move(self, event):
            if not self.pointer_input or self.done:
                return
            x, y = self._xy(event)
            p = self.pointer_input
            p['x'], p['y'] = x, y
            if p['kind'] in ('stir', 'ring'):
                self._circle_sample(x, y)
            elif p['kind'] == 'roll':
                radial = ((x-p['sx'])*math.cos(p['angle'])+(y-p['sy'])*math.sin(p['angle']))/self.radius
                p['maxd'] = max(p['maxd'], radial)
            elif p['kind'] == 'fire':
                self._fire_to(x)
            return 'break'

        def _up(self, event=None):
            if not self.pointer_input:
                return
            p = self.pointer_input
            held = self.local['elapsed'] - p['at']
            self.pointer_input = None
            self.sample = None
            self.reverse_time = self.reverse_angle = self.reverse_penalty = 0.0
            if p['kind'] in ('water', 'flour', 'soy', 'wine') and not p['held'] and held <= .20 and math.hypot(p['x']-p['sx'], p['y']-p['sy']) <= 10:
                self._dose(p['kind'], .07 if self.step == 'knead' else .08)
            elif p['kind'] == 'press' and held >= .18 and len(self.local['presses']) < 3:
                if .5 <= held <= .9:
                    score = 1.0
                elif .3 <= held < .5:
                    score = .5 + (held-.3)/.2*.5
                elif .9 < held <= 1.3:
                    score = 1.0 - (held-.9)/.4*.5
                else:
                    score = .25 if held < .3 else .5
                self.local['presses'].append(score)
                self.metrics['batch']['doughSmooth'] = sum(self.local['presses'])/len(self.local['presses'])
                self.bounce = 1.0
                self._spark(self.cx, self.cy-35, '#eee0bf', 9)
                self._say('松开，看看它自己回来。')
            elif p['kind'] == 'roll' and p['maxd'] >= .15 and self.local['sectors'] < 8:
                index = self.local['sectors']
                value = max(.10, 1-clamp(1.35*p['maxd'], 0, .90))
                self.metrics['hero']['wrapperEdge'][index] = value
                if value < .20:
                    self.metrics['hero']['wrapperHoles'].append({'angle': index*TAU/8, 'size': .08, 'patched': False, 'sector': index})
                    self._event('wrapperHole')
                    self._say('皮擀破了，用旁边的小面片补一下。')
                self.local['sectors'] += 1
                self.local['rotation'] += TAU/8
                self._spark(p['x'], p['y'], '#e8d9b8', 7)
            elif p['kind'] == 'seal' and held >= .18 and self.local['pleats'] >= 22:
                self.metrics['hero']['seal'] = 1.0 if held >= .45 else .65
                self.finish()
            elif p['kind'] == 'lid':
                if self.local['cooked'] >= 1:
                    moved = math.hypot(p['x']-p['sx'], p['y']-p['sy'])
                    if moved <= 12 or p['sy']-p['y'] >= .4*self.radius:
                        self.local['revealed'] = True
                        self._say(self._bun_comment(), 5)
                        self._persist()
                else:
                    self._say('火候急不得，等盖沿的汽稳下来。')
            self._persist()
            return 'break'

        def _dose(self, kind, value):
            b = self.metrics['batch']
            if kind in ('water', 'flour'):
                b['doughBalance'] = clamp(b['doughBalance'] + value*(1 if kind == 'water' else -1), -1, 1)
                if abs(b['doughBalance']) > .25:
                    self._say('水多了加面，面多了加水。')
            else:
                field = 'soyDose' if kind == 'soy' else 'wineDose'
                b[field] = clamp(b[field]+value, 0, 1.2)
                if b[field] > (.78 if kind == 'soy' else .85):
                    self._say('酱油倒多了咸。添一勺肉馅，还救得回来。' if kind == 'soy' else '水光多了，添一勺肉馅吧。')
                    if not any(e['type'] == kind+'Over' for e in self.metrics['events']):
                        self._event(kind+'Over')
            self._spark(self.cx+60, self.cy-70, '#bca264' if kind != 'flour' else P['paper'], 2)

        def _circle_sample(self, x, y):
            radius = math.hypot(x-self.cx, y-self.cy)/self.radius
            now = self.local['elapsed']
            angle = math.atan2(y-self.cy, x-self.cx)
            outer = 1.50 if self.step == 'pleat' else .85+self.tolerance
            inner = .50 if self.step == 'pleat' else .25-self.tolerance
            if not inner <= radius <= outer:
                self.sample = None
                return
            new = (x, y, angle, now)
            if self.sample is None:
                self.sample = new
                return
            px, py, pa, pt = self.sample
            distance = math.hypot(x-px, y-py)
            dt = now-pt
            if dt > .15 or distance > self.radius*.35:
                self.sample = new
                return
            if distance < 3:
                return
            delta = math.atan2(math.sin(angle-pa), math.cos(angle-pa))
            self.sample = new
            if self.step == 'filling':
                self.local['swirlVelocity'] = self.local.get('swirlVelocity', 0.0)*.6 + clamp(delta/max(dt, .004), -12, 12)*.4
                self.local['bowlSquash'] = min(1.0, self.local.get('bowlSquash', 0.0)+abs(delta)*.24)
                if delta > 0:
                    self.local['turns'] += delta/TAU
                    self.metrics['batch']['fillingBind'] = clamp(self.metrics['batch']['fillingBind']+delta/TAU/3)
                    self.reverse_time = self.reverse_angle = self.reverse_penalty = 0.0
                else:
                    self.reverse_time += dt
                    self.reverse_angle -= delta
                    if self.reverse_time >= .3 and self.reverse_angle >= math.radians(35) and self.reverse_penalty < .12:
                        penalty = min(.06, .12-self.reverse_penalty)
                        self.metrics['batch']['fillingBind'] = clamp(self.metrics['batch']['fillingBind']-penalty)
                        self.reverse_penalty += penalty
                        self.reverse_time = self.reverse_angle = 0.0
                        self._event('reverseMix')
                        self._say('搅反了，馅有点散。改回顺时针接着搅。')
                self.local['swirl'] += delta
            elif self.local['pleats'] < 22:
                self.local['cursor'] += delta
                new_frontier = clamp(self.local['cursor'], 0, TAU)
                old = self.local['frontier']
                if new_frontier > old:
                    self.local['frontier'] = new_frontier
                    target = min(22, int((new_frontier+1e-7)/TAU*22))
                    while self.local['pleats'] < target:
                        index = self.local['pleats']
                        good = .80-self.tolerance <= radius <= 1.20+self.tolerance
                        self.metrics['hero']['pleatClosed'][index] = int(good)
                        q = 1.0 if abs(radius-1) <= .10 else max(.4, 1-(abs(radius-1)-.10)*6)
                        self.local['pleatQ'].append(q if good else 0)
                        self.local['pleats'] += 1
                        pulse = self.local['pleatPulse']
                        if len(pulse) < 22:
                            pulse.extend([0.0] * (22-len(pulse)))
                        pulse[index] = 1.0
                        knot_y = self.cy-self.radius*.38
                        self._spark(self.cx+math.cos(angle)*self.radius*.32,
                                    knot_y+math.sin(angle)*self.radius*.25, P['gold'], 4)
                    self._update_evenness()
                    if target == 22:
                        self._say('侧边可补捏，按住中心一拧，就收口了。')

        def _update_evenness(self):
            qs = [q for q in self.local['pleatQ'] if q > 0]
            self.metrics['hero']['pleatEvenness'] = sum(qs)/max(1, len(qs))

        def _tap_pleat(self):
            index = self.local['tapStage']
            if index >= 6:
                return
            amount = (4, 4, 4, 4, 3, 3)[index]
            start = self.local['pleats']
            for i in range(start, min(22, start+amount)):
                self.metrics['hero']['pleatClosed'][i] = 1
                self.local['pleatQ'].append(1.0)
                self.local['pleatPulse'][i] = 1.0
                angle = (self.local['startAngle'] if self.local['startAngle'] is not None else -math.pi/2) + (i+.5)*TAU/22
                knot_y = self.cy-self.radius*.38
                self._spark(self.cx+math.cos(angle)*self.radius*.32,
                            knot_y+math.sin(angle)*self.radius*.25, P['gold'], 3)
            self.local['pleats'] = min(22, start+amount)
            self.local['frontier'] = self.local['pleats']/22*TAU
            self.local['tapStage'] += 1
            self._update_evenness()

        def _patch(self):
            if self.step == 'wrapper':
                hole = next((h for h in self.metrics['hero']['wrapperHoles'] if not h['patched']), None)
                if hole:
                    hole['patched'] = True
                    self.metrics['hero']['wrapperEdge'][hole['sector']] = .5
                    self._event('patchWrapper', True)
                    self._say('这处补好了，可以接着包。')
            elif self.step == 'pleat' and self.local['pleats'] >= 22:
                closed = self.metrics['hero']['pleatClosed']
                first = next((i for i, value in enumerate(closed) if not value), None)
                if first is not None:
                    for i in range(first, len(closed)):
                        if closed[i]:
                            break
                        closed[i] = 1
                        self.local['pleatQ'][i] = .85
                    self._update_evenness()
                    self._event('patchPleat', True)
                    self._say('这道缝补合了，可以继续封口。')

        def _fire_to(self, x):
            start, width = (430, 420) if self.art else (510, 260)
            self.local['fire'] = .25+clamp((x-start)/width)*.70

        def _finish_if_ready(self):
            if ((self.step == 'knead' and len(self.local['presses']) >= 3) or
                (self.step == 'filling' and self.local['turns'] >= 3) or
                (self.step == 'wrapper' and self.local['sectors'] >= 8) or
                (self.step == 'steam' and self.local['revealed'] and self.local['revealTime'] >= 1.5)):
                self.finish()

        def _key(self, event):
            key = event.keysym.lower()
            if self.reading_open:
                if key in ('escape', 'space', 'return'):
                    self._close_reading()
                return 'break'
            if key in ('space', 'return'):
                return  # GameApp routes these through action(); do not double-dispatch.
            kind = {'w': 'water', 'f': 'flour'} .get(key) if self.step == 'knead' else {'s': 'soy', 'w': 'wine', 'r': 'meat'}.get(key) if self.step == 'filling' else None
            if kind and self.pointer_input is None:
                box = self._tools()[kind]
                self._down(self._synthetic(box[0]+box[2]/2, box[1]+box[3]/2))
                return 'break'
            if self.step == 'steam' and key in ('left', 'right'):
                self.local['fire'] = clamp(self.local['fire']+(.1 if key == 'right' else -.1), .25, .95)
                return 'break'

        def _key_up(self, event):
            if event.keysym.lower() in ('w', 'f', 's', 'r') and self.pointer_input:
                return self._up()

        def _synthetic(self, x, y):
            class Event:
                pass
            e = Event()
            c = self.app.canvas
            e.x = x*getattr(c, 'scale_factor', 1)+getattr(c, 'offset_x', 0)
            e.y = y*getattr(c, 'scale_factor', 1)+getattr(c, 'offset_y', 0)
            return e

        def action(self, _event=None):
            """Space offers an equivalent accessible action, never a forced failure."""
            if self.reading_open:
                self._close_reading()
                return
            if self.done or not self.active:
                return
            if self.step == 'knead':
                if len(self.local['presses']) < 3:
                    self.local['presses'].append(1.0)
                    self.metrics['batch']['doughSmooth'] = sum(self.local['presses'])/len(self.local['presses'])
                    self.bounce = 1.0
                else:
                    self._finish_if_ready()
            elif self.step == 'filling':
                self.local['turns'] += 1/3
                self.metrics['batch']['fillingBind'] = clamp(self.metrics['batch']['fillingBind']+1/9)
                if self.local['turns'] >= 3-1e-7:
                    self.local['turns'] = 3
                    self._finish_if_ready()
            elif self.step == 'wrapper':
                if self.local['sectors'] < 8:
                    self.metrics['hero']['wrapperEdge'][self.local['sectors']] = .5
                    self.local['sectors'] += 1
                    self.local['rotation'] += TAU/8
                else:
                    self._finish_if_ready()
            elif self.step == 'pleat':
                self.local['filled'] = True
                if self.local['pleats'] < 22:
                    self.local['tapMode'] = True
                    self._tap_pleat()
                else:
                    self.metrics['hero']['seal'] = 1.0
                    self.finish()
            elif self.step == 'steam':
                if self.local['cooked'] >= 1 and not self.local['revealed']:
                    self.local['revealed'] = True
                    self._say(self._bun_comment(), 5)
                elif self.local['revealed']:
                    self._finish_if_ready()

        def _tick(self):
            self.job = None
            if not self.active or self.done:
                return
            now = time.perf_counter()
            delta = now-self.frame_at
            self.frame_at = now
            dt = min(delta, .08) if delta <= .25 and not self.paused else 0.0
            self._update(dt)
            self._draw()
            if self.active and not self.done:
                self.job = self.app.root.after(33, self._tick)

        def _update(self, dt):
            if self.reading_open:
                return
            self.local['elapsed'] += dt
            if self.step == 'pleat':
                self.local['pleatPulse'] = [value*math.exp(-dt*5.5)
                                            for value in self.local['pleatPulse']]
            p = self.pointer_input
            if p and p['kind'] in ('water', 'flour', 'soy', 'wine'):
                duration = self.local['elapsed']-p['at']
                if duration > .18:
                    amount_dt = min(dt, duration-.18) if not p['held'] else dt
                    p['held'] = True
                    self._dose(p['kind'], (.35 if self.step == 'knead' else .32)*amount_dt)
            if self.step == 'steam':
                if not self.local['revealed'] and self.local['cooked'] < 1:
                    s = self.local['steam']
                    self.local['steam'] += (self.local['fire']-s)*(1-math.exp(-dt/1.2))
                    self.local['cooked'] = clamp(self.local['cooked']+dt*(.05+.02*clamp(s/.55)))
                    self.local['steamTime'] += dt
                    if .45 <= s <= .65:
                        self.local['warm'] += dt
                    if s < .40:
                        self.local['lowSeconds'] += dt
                    if s > .80:
                        old = self.local['hotRun']
                        self.local['hotRun'] += dt
                        self.local['hotSeconds'] += max(0, self.local['hotRun']-1)-max(0, old-1)
                    else:
                        self.local['hotRun'] = 0.0
                    self.metrics['batch'].update(
                        steamWarmRatio=self.local['warm']/max(.001, self.local['steamTime']),
                        steamLowSeconds=self.local['lowSeconds'],
                        steamHeatStress=clamp(self.local['hotSeconds']/4))
                    if self.local['cooked'] >= 1:
                        self.local['fire'] = .55
                        self._say('汽稳了。提起竹盖，看看你的这一笼。', 5)
                if self.local['revealed']:
                    self.local['revealTime'] += dt
            if self.step == 'filling':
                local = self.local
                target = self.metrics['batch']['fillingBind']
                local['displayBind'] += (target-local.get('displayBind', 0.0))*(1-math.exp(-dt*7))
                if not self.pointer_input or self.pointer_input.get('kind') != 'stir':
                    local['swirlVelocity'] *= math.exp(-dt*5)
                    local['swirl'] += local['swirlVelocity']*dt*.25
                local['bowlSquash'] *= math.exp(-dt*6)
            if self.local['cultureTime'] is None and self.local['elapsed'] >= 3:
                self._remember_culture()
            self.bounce *= math.exp(-dt*5)
            for particle in self.particles[:]:
                particle[0] += particle[2]*dt
                particle[1] += particle[3]*dt
                particle[3] += 80*dt
                particle[4] -= dt
                if particle[4] <= 0:
                    self.particles.remove(particle)
            if self.local['elapsed']-self.persist_at >= 1:
                self.persist_at = self.local['elapsed']
                self._persist()

        def _draw_art(self, result=False):
            c = self.app.canvas
            image = self.art.render(self, result=result)
            size = c.content_size()
            if image.size != size:
                image = image.resize(size, Image.Resampling.LANCZOS)
            if self._art_photo is None or (self._art_photo.width(), self._art_photo.height()) != size:
                self._art_photo = ImageTk.PhotoImage(image, master=c)
            else:
                self._art_photo.paste(image)
            if self._art_item is None or not c.type(self._art_item):
                self._art_item = c.create_image(0, 0, anchor='nw', image=self._art_photo, tags=self.TAG)
            else:
                c.itemconfigure(self._art_item, image=self._art_photo)
            c.configure(cursor='arrow' if self.reading_open else 'hand2')

        def _draw(self):
            if self.art:
                self._draw_art(result=self.done)
                return
            c = self.app.canvas
            c.delete(self.TAG)
            if self.step == 'knead':
                self._draw_dough()
            elif self.step == 'filling':
                self._draw_filling()
            elif self.step == 'wrapper':
                self._draw_wrapper()
            elif self.step == 'pleat':
                self._draw_pleat()
            else:
                self._draw_steam()
            for x, y, vx, vy, life, color in self.particles:
                self._oval(x, y, 2, 1.5, color)
            feedback = self.feedback if self.local['elapsed'] < self.feedback_until else {
                'knead': '轻重有度，感受面的脾气。按住面团，再松手看它回来。',
                'filling': '按住调料瓶控量，在碗内顺时针搅打。多了可以加肉。',
                'wrapper': '从皮边向外短推。松手转皮，中间自然留厚。',
                'pleat': '一圈收廿二褶。停手也能接上，最后按住中心收口。',
                'steam': '左右调风门，可加可减。等汽稳，再提盖。',
            }[self.step]
            self._text(640, 590, '笼宝  ·  '+feedback, 16, width=1100, justify='center')
            if self.local['cultureTime'] is not None:
                self._text(640, 642, self.CULTURE[self.step], 12, fill='#c7cfb4', width=1110, justify='center')
            self._text(640, 690, '鼠标按住 / 拖动 · 空格可分段协作 · 失焦暂停，窗口缩放保留材料', 11, fill='#aab79f')

        def _draw_dough(self):
            b = self.metrics['batch']['doughBalance']
            held = self.pointer_input and self.pointer_input['kind'] == 'press'
            press = clamp((self.local['elapsed']-self.pointer_input['at'])/.7) if held else self.bounce*.15*math.sin(self.local['elapsed']*18)
            rx = 145*(1+press*.17+max(0, b)*.1)
            ry = 105*(1-press*.25)
            smooth = self.metrics['batch']['doughSmooth']
            # Layered light and contour keep the no-Pillow fallback tactile too.
            self._oval(self.cx+5, self.cy+22, rx+9, ry+11, '#253126')
            self._oval(self.cx, self.cy+4, rx+2, ry+2, '#d4c09a')
            self._oval(self.cx-8, self.cy-9, rx, ry, '#f1e2c2', '#fff3db', 2)
            self._oval(self.cx-18, self.cy-28, rx*.70, ry*.51, '#f6e9ce')
            for i in range(int(16*(1-smooth))):
                a = i*2.399
                distance = .2 + ((i*29) % 13)/19
                x, y = self.cx+math.cos(a)*rx*distance, self.cy+math.sin(a)*ry*distance*.72
                self._oval(x, y, 1.3+(i%3)*.6, .8, '#c4ac83' if i%3 else '#fff3d8')
            if b < -.1:
                for i in range(7):
                    a = i*.90+.2
                    x, y = self.cx+math.cos(a)*rx*.66, self.cy+math.sin(a)*ry*.59
                    self.app.canvas.create_line(x, y, x-8, y-3, x-17, y-11,
                        fill='#a38a62', width=2, smooth=True, tags=self.TAG)
                    self.app.canvas.create_line(x+1, y-1, x-7, y-4, fill='#f9edcf', width=1, tags=self.TAG)
            if b > .25:
                for i in range(4):
                    x = self.cx-60+i*38
                    self.app.canvas.create_line(x, self.cy+ry*.50, x+4, self.cy+ry*.82, x+13, self.cy+ry*.91,
                        fill='#e6d4ae', width=2, smooth=True, tags=self.TAG)
            if press > .12:
                self._oval(self.cx, self.cy-12, rx*.24*press, ry*.14*press, '#d6c19a')
                self.app.canvas.create_arc(self.cx-rx*.24*press, self.cy-12-ry*.14*press,
                    self.cx+rx*.24*press, self.cy-12+ry*.14*press, start=12, extent=156,
                    style='arc', outline='#fff2d5', width=1, tags=self.TAG)
            tools = self._tools()
            self._button(tools['water'], '水勺 · 按住加水')
            self._button(tools['flour'], '面筛 · 按住加面')
            self._text(640, 200, '水多了加面，面多了加水', 17, fill=P['gold'])
            for i in range(3):
                self._oval(610+i*30, 458, 7, 7, P['gold'] if i < len(self.local['presses']) else '#67715b')
            if len(self.local['presses']) >= 3:
                self._button(tools['finish'], '成团了，盖上湿布')
            elif not held:
                self.app.canvas.create_arc(570, 280, 710, 390, start=20, extent=140, style='arc', outline=P['gold'], dash=(4, 5), width=2, tags=self.TAG)

        def _draw_filling(self):
            b = self.metrics['batch']
            self._oval(self.cx+5, self.cy+12, 186, 177, '#2a3525')
            self._oval(self.cx, self.cy, 181, 174, P['paper'], P['bamboo'], 5)
            color = mix('#cf8e7b', '#855d4b', b['soyDose']/.9)
            self._oval(self.cx, self.cy, 163, 156, color)
            r = random.Random(331)
            for i in range(95):
                a = r.random()*TAU+self.local['swirl']*(.3+b['fillingBind']*.35)
                dist = math.sqrt(r.random())*145
                x, y = self.cx+math.cos(a)*dist, self.cy+math.sin(a)*dist*.95
                self._oval(x, y, 5+r.random()*7, 3+r.random()*3, mix('#e6b29a', color, r.random()*.8))
                if i % 6 == 0:
                    self.app.canvas.create_line(x, y, x+4, y+8, fill='#586e46', width=3, tags=self.TAG)
            if b['fillingBind'] > .2:
                for i in range(6):
                    rr = 48+i*16
                    self.app.canvas.create_arc(self.cx-rr, self.cy-rr, self.cx+rr, self.cy+rr,
                        start=i*41+self.local['swirl']*20, extent=140, style='arc', outline='#e4b596', width=2, tags=self.TAG)
            if b['wineDose'] > .65:
                self.app.canvas.create_arc(487, 198, 793, 502, start=210, extent=100, style='arc', outline='#e0c179', width=5, tags=self.TAG)
            tools = self._tools()
            for kind, title, field in [('soy', '酱油', 'soyDose'), ('wine', '料酒', 'wineDose')]:
                self._button(tools[kind], title+' · 按住倒')
                xx, yy, ww, hh = tools[kind]
                self.app.canvas.create_rectangle(xx-20, yy+hh*(1-clamp(b[field]/1.2)), xx-13, yy+hh, fill=P['gold'], outline='', tags=self.TAG)
                for val in ((.42, .58) if kind == 'soy' else (.4, .65)):
                    y = yy+hh*(1-val/1.2)
                    self.app.canvas.create_line(xx-26, y, xx-7, y, fill=P['paper'], tags=self.TAG)
            self._button(tools['meat'], '添一勺肉馅')
            if self.local['turns'] >= 3:
                self._button(tools['finish'], '有劲了，收好这碗馅')
            else:
                self.app.canvas.create_arc(533, 243, 747, 457, start=45, extent=250, style='arc', outline=P['gold'], dash=(4, 5), width=2, tags=self.TAG)
            self._text(230, 230, '顺着一个方向搅\n馅才不会散', 18, width=220, justify='center')

        def _draw_wrapper(self):
            edges = self.metrics['hero']['wrapperEdge']
            points = []
            for i in range(80):
                a = i/80*TAU
                value = edges[int(i/80*8)]
                rr = self.radius*(1+(1-value)*.07)
                points.extend([self.cx+math.cos(a)*rr, self.cy+math.sin(a)*rr])
            self.app.canvas.create_polygon(points, fill='#e9d9b7', outline=P['paper'], width=3, smooth=True, tags=self.TAG)
            for i, thickness in enumerate(edges):
                a = i*TAU/8+self.local['rotation']
                x, y = self.cx+math.cos(a)*139, self.cy+math.sin(a)*139
                self._oval(x, y, 14, 8, mix('#a7b390', '#eee0c1', thickness))
            for hole in self.metrics['hero']['wrapperHoles']:
                a = hole['angle']+self.local['rotation']
                x, y = self.cx+math.cos(a)*133, self.cy+math.sin(a)*133
                self._oval(x, y, 14, 9, '#dfcfa9' if hole['patched'] else P['wood'], '#b7a17a', 1)
            # Upper material cross-section, deliberately not a numeric gauge.
            self.app.canvas.create_polygon(480, 170, 610, 155, 670, 155, 800, 170, 800, 178, 670, 177, 610, 177, 480, 178,
                fill=P['paper'], outline='#c7b58f', tags=self.TAG)
            self._text(640, 142, '中间留骨，边上留路', 13, fill=P['gold'])
            p = self.pointer_input
            if p and p['kind'] == 'roll':
                angle = p['angle']
                x, y = p['x'], p['y']
                dx, dy = math.sin(angle)*70, -math.cos(angle)*70
                self.app.canvas.create_line(x-dx, y-dy, x+dx, y+dy, fill='#b89b64', width=14, capstyle='round', tags=self.TAG)
            else:
                self.app.canvas.create_line(742, 347, 820, 347, fill=P['gold'], width=2, dash=(5, 4), arrow='last', tags=self.TAG)
            self._text(240, 280, '短推，松手\n面皮会自己转过来', 17, width=235, justify='center')
            self._button(self._tools()['patch'], '小面片 · 补一处')
            if self.local['sectors'] >= 8:
                self._button(self._tools()['finish'], '放下擀面杖')

        def _draw_pleat(self):
            progress = clamp(self.local['frontier']/TAU)
            radius = 140-4*progress
            height = radius*.78
            cx, cy = self.cx, self.cy
            c = self.app.canvas
            start = self.local['startAngle']
            start = -math.pi/2 if start is None else float(start)
            closed = self.metrics['hero']['pleatClosed']
            evenness = self.metrics['hero']['pleatEvenness']
            self._oval(cx+3, cy+height*.61, radius*.86, height*.20, '#253126')
            # A rounded dome with a short gathered crown reads as a bun rather than a flower.
            outline = [(cx-radius*.77, cy+height*.25)]
            outline.extend((x, y) for x, y in _quadratic((cx-radius*.77, cy+height*.25),
                (cx-radius*.99, cy-height*.12), (cx-radius*.14, cy-height*.91), 18)[1:])
            outline.extend((x, y) for x, y in _quadratic((cx-radius*.14, cy-height*.91),
                (cx+radius*.56, cy-height), (cx+radius*.78, cy+height*.24), 18)[1:])
            outline.extend((x, y) for x, y in _quadratic((cx+radius*.78, cy+height*.24),
                (cx+radius*.61, cy+height*.77), (cx, cy+height*.78), 16)[1:])
            outline.extend((x, y) for x, y in _quadratic((cx, cy+height*.78),
                (cx-radius*.55, cy+height*.72), (cx-radius*.77, cy+height*.25), 14)[1:])
            c.create_polygon([coordinate for point in outline for coordinate in point],
                fill='#ead9b7', outline='#fff3d8', width=2, smooth=True, tags=self.TAG)
            self._oval(cx-radius*.07, cy-height*.28, radius*.66, height*.59, '#f3e5c6')
            if self.local['filled'] and progress < .63:
                opening = clamp(1-progress/.72)
                self._oval(cx, cy+height*.08, radius*(.25*opening+.025), height*(.17*opening+.02),
                    mix('#cf8e7b', '#855d4b', self.metrics['batch']['soyDose']/.9))
            knot_y = cy-height*.46
            for i in range(min(22, self.local['pleats'])):
                a = start+(i+.5)*TAU/22
                is_closed = bool(closed[i])
                if not is_closed:
                    ex, ey = cx+math.cos(a)*radius*.50, cy+math.sin(a)*height*.50
                    self._oval(ex, ey, radius*.036, height*.028,
                        mix('#cf8e7b', '#855d4b', self.metrics['batch']['soyDose']/.9), '#a85843', 1)
                    continue
                jitter = (1-evenness)*math.sin(i*3.1)*.035
                inner = (cx+math.cos(a+jitter)*radius*.055, knot_y+math.sin(a+jitter)*radius*.035)
                control = (cx+math.cos(a+.055+jitter)*radius*.22,
                           cy-height*.10+math.sin(a+.055+jitter)*height*.17)
                edge = (cx+math.cos(a+jitter)*radius*.39, cy+math.sin(a+jitter)*height*.32)
                pulse = self.local['pleatPulse'][i]
                points = _quadratic(inner, control, edge, 10)
                c.create_line(*[coordinate for point in points for coordinate in point],
                    smooth=True, fill='#92754f', width=2+1.3*pulse, capstyle='round', tags=self.TAG)
                shifted = [(x-1, y-1) for x, y in points]
                c.create_line(*[coordinate for point in shifted for coordinate in point],
                    smooth=True, fill='#fff4d7', width=1, capstyle='round', tags=self.TAG)
            self._oval(cx, knot_y, radius*.105, height*.083, '#ecd9b8', '#cdb58b', 1)
            self._oval(cx-2, knot_y-2, radius*.060, height*.043, '#fff5df')
            if progress >= 1 and self.metrics['hero']['seal'] < .65:
                self._oval(cx, knot_y+3, 5, 3, '#9d7351')
            self.app.canvas.create_oval(self.cx-self.radius, self.cy-self.radius, self.cx+self.radius, self.cy+self.radius,
                outline='#b6ae7c', dash=(4, 7), width=2, tags=self.TAG)
            a = start+self.local['frontier']
            x, y = self.cx+math.cos(a)*self.radius, self.cy+math.sin(a)*self.radius
            self._oval(x, y, 16, 16, '', P['gold'], 3)
            tools = self._tools()
            if self.local['pleats'] == 0:
                self._button(tools['mode'], '六段点捏' if not self.local['tapMode'] else '已用六段点捏')
            if not self.local['filled']:
                self._button(tools['fill'], '落下一勺馅')
            if self.local['pleats'] >= 22:
                self._button(tools['patch'], '补捏一处侧边')
                self._text(640, 350, '按住\n一拧封口', 16, fill='#514c34', justify='center')
            self._text(240, 280, '沿着边慢慢捏。\n停手后还可以接着捏。', 17, width=250, justify='center')

        def _draw_bun(self, x, y, radius, data, tasted=False):
            batch, hero = self.metrics['batch'], self.metrics['hero']
            height = radius*.75*data.get('steamLift', 1)*(1-.45*data['collapseAmount'])
            width = radius*(1+max(0, batch['doughBalance'])*.1)
            self._oval(x+2, y+height*.20, width+3, height, '#655333')
            self._oval(x, y, width, height, '#ecdcb8', '#d5bf95', 2)
            if data['hero']:
                for sector, thickness in enumerate(hero['wrapperEdge']):
                    a = sector*TAU/8
                    if thickness > .65:
                        self._oval(x+math.cos(a)*width*.88, y+math.sin(a)*height*.84,
                                   5+thickness*4, 2+thickness*2, '#e1cda5', '#c4ad82')
                    elif thickness < .30:
                        self._oval(x+math.cos(a)*width*.83, y+math.sin(a)*height*.80,
                                   5, 3, '#d2c49e')
            for i in range(22):
                a = i*TAU/22
                closed = hero['pleatClosed'][i] if data['hero'] else 1
                if closed:
                    self.app.canvas.create_line(x+math.cos(a)*width*.89, y+math.sin(a)*height*.85,
                        x+math.cos(a+.1)*18, y+math.sin(a+.1)*13, fill='#bdab81', width=1, tags=self.TAG)
                elif data['hero']:
                    self._oval(x+math.cos(a)*width*.8, y+math.sin(a)*height*.8, 6, 4, data['fillingColor'])
            self._oval(x, y, 7 if not data['hero'] or hero['seal'] >= .85 else 13, 5, '#d4be94' if hero['seal'] >= .85 or not data['hero'] else data['fillingColor'])
            if data['hero']:
                for hole in hero['wrapperHoles']:
                    a = hole['angle']
                    self._oval(x+math.cos(a)*width*.75, y+math.sin(a)*height*.75, 7, 5,
                               '#d2bc92' if hole['patched'] else data['fillingColor'])
            rough = int((1-batch['doughSmooth'])*7)
            for i in range(rough):
                a = i*2.4
                self._oval(x+math.cos(a)*width*.65, y+math.sin(a)*height*.55, 3, 1.5, '#d9c69f')
            if batch['doughBalance'] < -.1:
                self.app.canvas.create_line(x-22, y+15, x-13, y+22, x-7, y+16, fill='#b9a680', tags=self.TAG)
            if tasted and data['hero']:
                self._oval(x+width*.48, y+height*.45, width*.56, height*.52, '#f3e8c9', '#bda782', 2)
                self._oval(x+width*.49, y+height*.45, width*.43, height*.36, data['fillingColor'])
                for i in range(5 if data['fillingLoose'] > .3 else 2):
                    self._oval(x+width*.3+i*6, y+height*.43+(i%2)*5, 4, 3, '#c69a7b')
                if data['freeLiquid'] > .1:
                    self.app.canvas.create_line(x+width*.25, y+height*.68, x+width*.72, y+height*.68, fill='#e5c477', width=2, tags=self.TAG)

        def _draw_steam(self):
            revealed = self.local['revealed']
            self._oval(640, 370, 255, 161, '#7e633d', '#c7ac72', 5)
            self._oval(640, 352, 253, 160, '#c4ac77', '#dcc795', 4)
            for i in range(-6, 7):
                x = 640+i*32
                self.app.canvas.create_line(x, 228, x+40, 474, fill='#a48b59', width=2, tags=self.TAG)
            if revealed:
                buns = derive_buns(self.metrics)
                positions = [(640, 416), (535, 310), (645, 281), (754, 315), (526, 408), (754, 409)]
                for i in (1, 2, 3, 4, 5, 0):
                    x, y = positions[i]
                    self._draw_bun(x, y, 57 if i == 0 else 51, buns[i], self.local['tasted'])
                fog = max(0, 1-self.local['revealTime']/2)
                for i in range(int(14*fog)):
                    a = i*2.4+self.local['revealTime']
                    self._oval(640+math.cos(a)*(70+self.local['revealTime']*55), 340+math.sin(a)*70, 38, 22, '#d1d4bd', '')
                if self.local['revealTime'] >= 1.5:
                    self._button(self._tools()['taste'], '尝一口，看看馅')
                    self._button(self._tools()['finish'], '端上这一笼')
            else:
                wobble = math.sin(self.local['elapsed']*17)*2 if self.local['steam'] > .8 else 0
                self._oval(640+wobble, 328, 255, 160, '#a48b56', '#dcc795', 4)
                for i in range(-7, 8):
                    x = 640+i*28
                    reach = math.sqrt(max(0, 1-(i/9)**2))*133
                    self.app.canvas.create_line(x, 328-reach, x, 328+reach, fill='#bfaa72', width=3, tags=self.TAG)
                self._oval(640, 263 if self.local['cooked'] < 1 else 253, 39, 21, '#8b7348', '#dfcb98', 4)
                steam = self.local['steam']
                for i in range(10):
                    x = 440+i*44
                    phase = (self.local['elapsed']*(.35+steam)+i*.3)%1
                    self.app.canvas.create_line(x, 365-phase*90, x+8, 340-phase*90, x-5, 325-phase*90,
                        smooth=True, fill='#aeb89d' if steam < .4 else '#e1e1c7', width=2+steam*2, tags=self.TAG)
                self._button(self._tools()['less'], '小 火')
                self._button(self._tools()['more'], '大 火')
                self._button(self._tools()['fire'], '拖动风门调火')
                position = 510+(self.local['fire']-.25)/.70*260
                self.app.canvas.create_line(position, 485, position, 523, fill=P['gold'], width=6, tags=self.TAG)
                if self.local['cooked'] >= 1:
                    self._text(640, 193, '熟度到了 · 点击把手或上提揭盖', 17, fill=P['gold'])
                else:
                    self._text(230, 290, '保持火候平稳\n等包子蒸熟', 17, width=225, justify='center')

        def _bun_comment(self):
            buns = derive_buns(self.metrics)
            if any(b['collapsed'] for b in buns):
                return '有一只塌了点，下次试着把火收小些。'
            if self.metrics['hero']['pleatClosed'].count(0):
                return '这里有道缝，下次把皮补好，褶口也捏严些。'
            if any(h.get('patched') for h in self.metrics['hero']['wrapperHoles']):
                return '补过的那处也没再破，先尝尝。'
            if self.metrics['batch']['soyDose'] > .78:
                return '酱油放多了些，下一笼少倒一点。'
            return '蒸好了，趁热尝尝吧。'

        def _grade(self):
            b, h, pad = self.metrics['batch'], self.metrics['hero'], self.tolerance
            if self.step == 'knead':
                good = abs(b['doughBalance']) <= .10+pad and b['doughSmooth'] >= .80-pad
                okay = abs(b['doughBalance']) <= .25+pad and b['doughSmooth'] >= .50-pad
            elif self.step == 'filling':
                good = .42-pad <= b['soyDose'] <= .58+pad and .40-pad <= b['wineDose'] <= .65+pad and b['fillingBind'] >= .85-pad
                okay = .25-pad <= b['soyDose'] <= .78+pad and .20-pad <= b['wineDose'] <= .85+pad and b['fillingBind'] >= .65-pad
            elif self.step == 'wrapper':
                holes = any(not x['patched'] for x in h['wrapperHoles'])
                good = all(.4-pad <= v <= .65+pad for v in h['wrapperEdge']) and not holes
                okay = sum(.3-pad <= v <= .8+pad for v in h['wrapperEdge']) >= 6 and all(.2 <= v <= .9+pad for v in h['wrapperEdge']) and not holes
            elif self.step == 'pleat':
                missing = h['pleatClosed'].count(0)
                good = missing == 0 and h['pleatEvenness'] >= .75-pad and h['seal'] >= .85
                okay = missing <= 2 and h['pleatEvenness'] >= .45-pad and h['seal'] >= .65
            else:
                good = b['steamWarmRatio'] >= .75-pad and b['steamHeatStress'] <= .15+pad
                okay = b['steamWarmRatio'] >= .45-pad and b['steamHeatStress'] <= .50+pad
            return '惊艳' if good else '合格' if okay else '普通'

        def _remember_culture(self):
            if self.local['cultureTime'] is None:
                self.local['cultureTime'] = self.local['elapsed']
            if self.step not in self.metrics['cultureSeen']:
                self.metrics['cultureSeen'].append(self.step)
            journal = self.app.state.setdefault('kitchen_memories', [])
            if self.CULTURE[self.step] not in journal:
                journal.append(self.CULTURE[self.step])

        def finish(self):
            if self.done:
                return
            self._remember_culture()
            quality = self._grade()
            average = {'惊艳': 3.0, '合格': 2.0, '普通': 1.0}[quality]
            self.scores = [average]*3
            self.done = True
            self.result_quality = quality
            self.result_average = average
            for event in self.metrics['events']:
                if event['type'] == 'soyOver' and self.metrics['batch']['soyDose'] <= .78:
                    event['corrected'] = True
                elif event['type'] == 'wineOver' and self.metrics['batch']['wineDose'] <= .85:
                    event['corrected'] = True
                elif event['type'] == 'reverseMix' and self.metrics['batch']['fillingBind'] >= .85:
                    event['corrected'] = True
            self.metrics['buns'] = derive_buns(self.metrics)
            self.stop()
            route = self.node.get('quality_routes', {}).get(quality, {})
            self.result_next = route.get('next', self.node.get('next', ''))
            self.app.apply_minigame_result(self.node, quality, average, self.scores, replay=self.replay)
            self.result_ready = True
            self.render_result(quality, average)

        def continue_story(self):
            self.stop()
            super().continue_story()

        def render_result(self, quality, average):
            if self.art:
                self.stop()
                self.app.clear_canvas()
                self._art_item = None
                self.reading_open = False
                self._bind_inputs()
                self._draw_art(result=True)
                return
            self.app.clear_canvas()
            c = self.app.canvas
            c.create_rectangle(0, 0, WIDTH, HEIGHT, fill=P['ink'], outline='')
            c.create_text(640, 80, text=self.RESULT_TITLE, fill=P['paper'], font=self.app.display_font(26, 'bold'))
            c.create_text(640, 130, text=quality+' · '+self.SPECS[self.step][0], fill=P['gold'], font=self.app.font(18))
            if self.step == 'steam':
                self._draw_steam()
                self._text(640, 573, self._bun_comment(), 17)
            else:
                if self.step == 'knead':
                    self._draw_dough()
                elif self.step == 'filling':
                    self._draw_filling()
                elif self.step == 'wrapper':
                    self._draw_wrapper()
                else:
                    self._draw_pleat()
                self._text(640, 566, self.RESULT_LINES[quality], 16)
            self._text(640, 594, self.CULTURE[self.step], 11, fill='#c7cfb4', width=1100, justify='center')
            self.app.draw_button(380, 620, 240, 50, '再试一次', self.app.replay_minigame)
            self.app.draw_button(650, 620, 250, 50, self.RESULT_BUTTON, self.continue_story, primary=True)
            self._text(640, 697, '补救后按最终状态保留；三种结果都能继续故事。', 11, fill='#c0c7b0')

    return CookingStepMiniGame
