"""Playable Tk fallback with the same Chapter 2 save and result contracts."""
import copy
import math
import random


def build_native_games(Base, ingredients, rounds):
    class Chapter2Native(Base):
        def __init__(self, app, node):
            super().__init__(app, node)
            self.node_id = app.current_node_id
            defaults = ({'selected': None, 'tried': []} if node['type'] == 'confrontation'
                        else {'round': 0, 'cards': [], 'matched': [], 'misses': 0, 'finished': False}
                        if node.get('gameplay') == 'ingredient_match'
                        else {'stage': 0, 'rubbed': [], 'finished': False})
            defaults.update(copy.deepcopy(app.state.setdefault('chapter2_progress', {}).get(self.node_id, {})))
            self.progress = defaults
            self.open_cards = []
            self.busy = False
            self.feedback = ''
            self.rub_binding = None
            self.canvas_bindings = []

        def persist(self):
            self.app.state.setdefault('chapter2_progress', {})[self.node_id] = copy.deepcopy(self.progress)
            self.app.state['node'] = self.node_id
            self.app.save_manager.save('auto', self.app.state)

        def start(self):
            self.app.mode = 'minigame'
            self.app.cancel_jobs()
            self.render_stage()

        def stop(self):
            if self.job:
                self.app.root.after_cancel(self.job)
                self.job = None
            for event, binding in self.canvas_bindings:
                self.app.canvas.unbind(event, binding)
            self.canvas_bindings.clear()
            self.persist()

        def shell(self, instruction):
            app, c = self.app, self.app.canvas
            for event, binding in self.canvas_bindings:
                c.unbind(event, binding)
            self.canvas_bindings.clear()
            app.clear_canvas()
            c.create_rectangle(0, 0, 1280, 720, fill='#1f2421', outline='')
            c.create_text(58, 42, anchor='w', text=self.node.get('title', self.node.get('game_config', {}).get('title', '')), fill='#f3ebd8', font=app.display_font(25))
            c.create_text(58, 87, anchor='w', text=instruction, fill='#d1a44e', font=app.font(14), width=1160)
            c.create_rectangle(40, 603, 1240, 682, fill='#242c23', outline='')
            c.create_text(62, 641, anchor='w', text=self.feedback or '慢慢来，手边的味道和记忆都会留下。', fill='#f3ebd8', font=app.font(15), width=1150)

        def complete(self, quality):
            self.persist()
            average = {'惊艳': 3., '合格': 2., '普通': 1.}[quality]
            self.app.apply_minigame_result(self.node, quality, average, [average] * 3, replay=self.replay)
            self.app.mini_game = None
            self.stop()
            self.app.goto(self.node['quality_routes'][quality]['next'])
            self.app.autosave()

        def render_stage(self):
            if self.node['type'] == 'confrontation':
                return self.render_confrontation()
            if self.node.get('gameplay') == 'ingredient_match':
                return self.render_match()
            return self.render_rubbing()

        def render_match(self):
            p, c, app = self.progress, self.app.canvas, self.app
            if not p['finished'] and not p['cards']:
                p['cards'] = [name for name in rounds[p['round']] for _ in range(2)]
                random.shuffle(p['cards'])
                p['matched'] = []
                self.persist()
            self.feedback = ingredients.get(p.get('lastIngredient'), '')
            self.shell('迟迟的七味食材册 · 三轮配对，不限时、不扣命')
            found = set(sum(rounds[:p['round']], [])) | {p['cards'][i] for i in p['matched']}
            for i, name in enumerate(ingredients):
                app.draw_button(62 + i * 165, 125, 154, 50, name if name in found else '待认 · ' + name,
                                lambda n=name: self.review(n), disabled=name not in found, font_size=14)
            if p['finished']:
                c.create_oval(460, 210, 820, 510, fill='#e8dbb7', outline='#d1a44e', width=4)
                c.create_text(640, 350, text='嵊州七味\n一桌家乡味', fill='#394331', font=app.display_font(28), justify='center')
                for i, name in enumerate(ingredients):
                    a = i * math.tau / 7 - math.pi / 2
                    c.create_text(640 + 140 * math.cos(a), 350 + 110 * math.sin(a), text=name, fill='#394331', font=app.display_font(20))
                quality = '惊艳' if p['misses'] == 0 else '合格' if p['misses'] <= 6 else '普通'
                app.draw_button(485, 535, 310, 52, '把卡片递给迟迟', lambda: self.complete(quality), primary=True)
                return
            n = len(p['cards'])
            for i, name in enumerate(p['cards']):
                x = 145 + (i % 3) * 340
                y = 205 + (i // 3) * 155
                tag = 'c2card%d' % i
                opened = i in p['matched'] or i in self.open_cards
                c.create_rectangle(x, y, x + 310, y + 136, fill='#f3ebd8' if opened else '#c8ba94', outline='#d1a44e', width=2, tags=tag)
                if not opened:
                    for k in range(10, 310, 10):
                        c.create_line(x + k, y + 5, x + k, y + 131, fill='#a89c79', tags=tag)
                    c.create_rectangle(x + 130, y + 38, x + 180, y + 92, fill='#e8dabc', outline='#b84738', width=2, tags=tag)
                c.create_text(x + 155, y + 67, text=name if opened else '剡', fill='#394331' if opened else '#b84738', font=app.display_font(30), tags=tag)
                c.tag_bind(tag, '<Button-1>', lambda e, idx=i: self.flip(idx))
            if len(p['matched']) == n:
                app.draw_button(485, 535, 310, 52, '收齐七味食材' if p['round'] == 2 else '翻开下一组食材', self.next_round, primary=True)

        def review(self, name):
            self.progress['lastIngredient'] = name
            self.persist()
            self.render_match()

        def flip(self, index):
            p = self.progress
            if self.busy or index in p['matched'] or index in self.open_cards:
                return
            self.open_cards.append(index)
            if len(self.open_cards) == 2:
                a, b = self.open_cards
                if p['cards'][a] == p['cards'][b]:
                    p['matched'].extend([a, b])
                    p['lastIngredient'] = p['cards'][a]
                    self.open_cards = []
                else:
                    p['misses'] += 1
                    self.busy = True
                    self.job = self.app.root.after(750, self.flip_back)
            self.persist()
            self.render_match()

        def flip_back(self):
            self.job = None
            self.open_cards = []
            self.busy = False
            self.render_match()

        def next_round(self):
            p = self.progress
            p['round'] += 1
            if p['round'] == 3:
                p['finished'] = True
            else:
                p['cards'], p['matched'] = [], []
            self.persist()
            self.render_match()

        def render_rubbing(self):
            p, c, app = self.progress, self.app.canvas, self.app
            inscription = self.node['game_config']['result_lines']['惊艳'].split('「')[1].rstrip('」')
            self.shell(['压纸 · 把薄纸覆上老竹蒸笼盖', '涂铅 · 按住纸面来回轻涂，也可按「轻涂一笔」', '揭纸 · 读外公刻下的话'][min(p['stage'], 2)])
            c.create_oval(255, 125, 1025, 525, fill='#76643e', outline='#b59b66', width=6)
            for r in range(15, 193, 5):
                c.create_oval(640 - r * 1.9, 325 - r, 640 + r * 1.9, 325 + r, outline='#958056')
            if p['stage'] == 0:
                c.create_rectangle(800, 190, 1130, 450, fill='#f3ebd8', outline='#bda77b', stipple='gray75')
                app.draw_button(480, 539, 320, 52, '压好薄纸', self.action, primary=True)
            elif p['finished']:
                c.create_text(640, 320, text=inscription, width=650, fill='#f3ebd8', font=app.display_font(24), justify='center')
                app.draw_button(480, 539, 320, 52, '收好这段拓印', lambda: self.complete('惊艳'), primary=True)
            else:
                c.create_rectangle(265, 141, 1015, 510, fill='#f3ebd8', outline='#d1a44e')
                # Real short hatch strokes; the fifteen regions are statistics only.
                for x, y in p.get('strokes', []):
                    self.draw_graphite(x, y)
                c.create_text(640, 320, text=inscription, width=650, fill='#394331' if len(p['rubbed']) == 15 else '#c1bba4', font=app.display_font(24), justify='center')
                if p['stage'] == 1:
                    app.draw_button(270, 539, 250, 52, '轻涂一笔', self.action)
                    app.draw_button(610, 539, 400, 52, '铅印好了，准备揭纸', self.prepare_peel, disabled=len(p['rubbed']) < 15, primary=True)
                    for event in ('<Button-1>', '<B1-Motion>'):
                        binding = c.bind(event, self.rub_event, add='+')
                        self.canvas_bindings.append((event, binding))
                else:
                    app.draw_button(480, 539, 320, 52, '揭纸，读外公的字', self.action, primary=True)

        def draw_graphite(self, x, y):
            c = self.app.canvas
            for i in range(8):
                c.create_line(x - 15 + i * 4, y + 9, x - 3 + i * 4, y - 9, fill='#8d8e7a', width=1)

        def rub_event(self, event):
            c = self.app.canvas
            x, y = (event.x - c.offset_x) / c.scale_factor, (event.y - c.offset_y) / c.scale_factor
            if not 280 <= x <= 1000 or not 150 <= y <= 500:
                return
            cell = min(4, int((x - 265) / 750 * 5)) + 5 * min(2, int((y - 141) / 369 * 3))
            self.rub(x, y, cell)

        def rub(self, x, y, cell):
            p = self.progress
            p.setdefault('strokes', []).append([x, y])
            p['strokes'] = p['strokes'][-600:]
            new = cell not in p['rubbed']
            if new:
                p['rubbed'].append(cell)
            self.draw_graphite(x, y)
            self.persist()
            if new:
                self.render_rubbing()

        def prepare_peel(self):
            self.progress['stage'] = 2
            self.persist()
            self.render_rubbing()

        def action(self, _event=None):
            if self.node['type'] == 'confrontation':
                return self.present()
            if self.node.get('gameplay') == 'ingredient_match':
                return
            p = self.progress
            if p['stage'] == 0:
                p['stage'] = 1
            elif p['stage'] == 1:
                cell = next((i for i in range(15) if i not in p['rubbed']), None)
                if cell is not None:
                    for i in range(9):
                        self.rub(280 + cell % 5 * 145 + i * 13, 194 + cell // 5 * 115 + math.sin(i) * 22, cell)
                return
            elif not p['finished']:
                p['finished'] = True
            self.persist()
            self.render_rubbing()

        def render_confrontation(self):
            p, c, app = self.progress, self.app.canvas, self.app
            misses = app.state.setdefault('confrontation_misses', {}).get(self.node_id, 0)
            self.shell(self.node['prompt'])
            c.create_rectangle(60, 118, 1220, 288, fill='#243431', outline='#6f8f72')
            for x in range(60, 1220, 24):
                c.create_line(x, 119, x, 287, fill='#30433c')
            c.create_text(85, 148, anchor='w', text='工程师小满', fill='#c0d2c6', font=app.font(14))
            c.create_text(85, 201, anchor='w', text=self.node['statement'], width=1080, fill='#f3ebd8', font=app.display_font(24))
            c.create_text(1190, 148, anchor='e', text='心意余温 %d / 3' % (3 - misses), fill='#d1a44e', font=app.font(14))
            for i, item in enumerate(self.node['evidence']):
                if item['id'] not in app.state.setdefault('evidence', []):
                    app.state['evidence'].append(item['id'])
                y = 310 + i * 71
                tag = 'c2evidence%d' % i
                selected = p['selected'] == i
                c.create_rectangle(60, y, 1220, y + 63, fill='#d5d0bb' if item['id'] in p['tried'] else '#f3ebd8', outline='#d1a44e' if selected else '#293027', width=3, tags=tag)
                c.create_text(78, y + 18, anchor='w', text=item['label'], fill='#394331', font=app.display_font(17), tags=tag, width=1100)
                c.create_text(78, y + 44, anchor='w', text=item['detail'], fill='#4e5442', font=app.font(13), tags=tag, width=1100)
                c.tag_bind(tag, '<Button-1>', lambda e, idx=i: self.select(idx))
            app.draw_button(480, 539, 320, 52, '亮出此证', self.present, primary=True, disabled=p['selected'] is None)
            self.persist()

        def select(self, index):
            if self.progress['selected'] == index:
                return self.present()
            self.progress['selected'] = index
            self.persist()
            self.render_confrontation()

        def present(self):
            p = self.progress
            if p['selected'] is None:
                return
            evidence = self.node['evidence'][p['selected']]['id']
            accepted = evidence in [self.node['correct_evidence']] + self.node.get('acceptable_evidence', [])
            counters = self.app.state.setdefault('confrontation_misses', {})
            if not accepted:
                counters[self.node_id] = counters.get(self.node_id, 0) + 1
                if evidence not in p['tried']:
                    p['tried'].append(evidence)
                p['selected'] = None
                if counters[self.node_id] < 3:
                    self.feedback = '工程师小满：这件证物，还没有回答我的问题。'
                    self.persist()
                    return self.render_confrontation()
                counters[self.node_id] = 2
            self.stop()
            self.app.mini_game = None
            self.app.mode = 'story'
            self.app.state['chapter2_progress'].pop(self.node_id, None)
            self.app.present_evidence(self.node, evidence)

    return Chapter2Native
