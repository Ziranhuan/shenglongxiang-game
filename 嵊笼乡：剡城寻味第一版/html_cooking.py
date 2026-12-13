"""Run the original HTML craft scenes inside the desktop game's canvas."""
from __future__ import annotations

import copy
import json
import os
from pathlib import Path
import queue
import subprocess
import sys
import threading
import time
import tkinter as tk

from chapter1_cooking import derive_buns

HTML_SCENES = {
    'knead': '和面试玩.html',
    'filling': '调馅试玩.html',
    'wrapper': '制皮试玩.html',
    'pleat': '收褶试玩-视觉重做.html',
    'steam': '蒸制试玩.html',
}
FIELDS = {
    'knead': ('batch', ('doughBalance', 'doughSmooth')),
    'filling': ('batch', ('soyDose', 'wineDose', 'fillingBind')),
    'wrapper': ('hero', ('wrapperEdge', 'wrapperHoles')),
    'pleat': ('hero', ('pleatClosed', 'pleatEvenness', 'seal')),
    'steam': ('batch', ('steamWarmRatio', 'steamLowSeconds', 'steamHeatStress', 'steamActiveSeconds', 'hotDose')),
}


def merge_material(metrics, step, result):
    """Each scene owns its fields; pleating must not erase wrapper damage."""
    raw = copy.deepcopy(result if step == 'steam' else result.get(step, result))
    source, names = FIELDS[step]
    for name in names:
        if name in raw:
            metrics[source][name] = copy.deepcopy(raw[name])
    metrics[step] = raw
    if step == 'steam' and raw.get('basketState', {}).get('v') == 3:
        metrics['basketState'] = copy.deepcopy(raw['basketState'])
    prior = [e for e in metrics['events'] if e.get('step') != step]
    for event in raw.get('events', []):
        if isinstance(event, dict):
            if step == 'steam' and event.get('step', step) != step:
                continue
            event = copy.deepcopy(event)
            event['step'] = step
            event.setdefault('corrected', bool(event.get('resolved', False)))
            prior.append(event)
    metrics['events'] = prior
    return raw


def build_html_cooking_class(NativeCooking):
    class HtmlCookingStepMiniGame(NativeCooking):
        def __init__(self, app, node):
            super().__init__(app, node)
            self.html_enabled = self.step in HTML_SCENES
            self.html_frame = None
            self.html_process = None
            self.html_queue = queue.Queue()
            self.html_job = None
            self.html_completed = False
            self.html_raw = copy.deepcopy(self.metrics['steps'].get(self.step, {}).get('html', {}))
            if self.metrics['steps'].get(self.step, {}).get('complete'):
                self.html_raw = {}
            self.html_ready = False
            self.html_last_save = time.monotonic()

        def start(self):
            if not self.html_enabled:
                return super().start()
            self.app.mode = 'minigame'
            self.app.cancel_jobs()
            self.active = True
            self.app.clear_canvas()
            self.html_frame = tk.Frame(self.app.canvas, background='#1f2421')
            self.html_frame.place(x=0, y=0, relwidth=1, relheight=1)
            tk.Label(self.html_frame, text='正在走进老宅厨房…', bg='#1f2421',
                     fg='#f3ebd8', font=self.app.font(18)).pack(expand=True)
            self.html_frame.update_idletasks()
            try:
                self._launch_html()
            except (OSError, ValueError) as exc:
                self._html_error(str(exc))

        def _launch_html(self):
            self.html_ready = False
            self.html_queue = queue.Queue()
            base = Path(__file__).resolve().parent
            project = base.parent
            scene = project / ('docs/chapter2-minigames.js' if getattr(self, 'chapter2', False) else HTML_SCENES[self.step])
            if not scene.is_file():
                raise FileNotFoundError('找不到小游戏文件：' + str(scene))
            payload = {'step': self.step, 'project': str(project),
                       'parent': self.html_frame.winfo_id(),
                       'width': self.html_frame.winfo_width(),
                       'height': self.html_frame.winfo_height()}
            if getattr(self, 'chapter2', False):
                from engine import IngredientMatchMiniGame
                payload.update(chapter2=True, node=self.node,
                               progress=copy.deepcopy(self.progress),
                               misses=self.app.state.get('confrontation_misses', {}).get(self.node_id, 0),
                               data={'ingredients': IngredientMatchMiniGame.INGREDIENTS,
                                     'ingredient_rounds': IngredientMatchMiniGame.STAGE_PAIRS})
            else:
                host_metrics = {key: copy.deepcopy(self.metrics.get(key, {}))
                                for key in ('knead', 'filling', 'wrapper', 'pleat', 'steam')}
                host_metrics[self.step] = copy.deepcopy(self.html_raw)
                if self.step == 'steam':
                    host_metrics['batch'] = copy.deepcopy(self.metrics['batch'])
                    host_metrics['hero'] = copy.deepcopy(self.metrics['hero'])
                payload.update(craftBonus=self.craft_bonus, metrics=host_metrics,
                               stepLabel=self.SPECS[self.step][0], resultButton=self.RESULT_BUTTON)
            env = os.environ.copy()
            env['PYTHONIOENCODING'] = 'utf-8'
            self.html_process = subprocess.Popen(
                [sys.executable, str(base / 'html_cooking_host.py')],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                text=True, encoding='utf-8', bufsize=1, env=env,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0,
            )
            self.html_process.stdin.write(json.dumps(payload, ensure_ascii=True) + '\n')
            self.html_process.stdin.flush()
            events, process = self.html_queue, self.html_process

            def read_events():
                for line in process.stdout:
                    try:
                        events.put(json.loads(line))
                    except ValueError:
                        pass

            def read_errors():
                tail = []
                for line in process.stderr:
                    tail.append(line.rstrip())
                    tail = tail[-8:]
                    events.put({'kind': 'diagnostic', 'data': '\n'.join(tail)})

            threading.Thread(target=read_events, daemon=True).start()
            threading.Thread(target=read_errors, daemon=True).start()
            self.html_deadline = time.monotonic() + 35
            self.html_diagnostic = ''
            self.html_job = self.app.root.after(50, self._poll_html)

        def _poll_html(self):
            self.html_job = None
            if not self.active or not self.html_process:
                return
            while not self.html_queue.empty():
                message = self.html_queue.get_nowait()
                kind, data = message.get('kind'), message.get('data') or {}
                if kind == 'ready':
                    self.html_ready = True
                elif kind == 'snapshot' and not self.html_completed:
                    if getattr(self, 'chapter2', False):
                        self.progress = copy.deepcopy(data.get('progress', {}))
                        if self.node.get('type') == 'confrontation':
                            self.app.state.setdefault('confrontation_misses', {})[self.node_id] = int(data.get('misses', 0))
                    else:
                        self.html_raw = merge_material(self.metrics, self.step, data)
                    self._persist()
                    if time.monotonic() - self.html_last_save >= 5:
                        self.app.autosave()
                        self.html_last_save = time.monotonic()
                elif kind == 'complete':
                    self._complete_html(data)
                    if getattr(self, 'chapter2', False):
                        return
                elif kind == 'continue' and self.html_completed:
                    self.continue_story()
                    return
                elif kind == 'replay':
                    self.stop()
                    self.app.replay_minigame()
                    return
                elif kind == 'menu':
                    self.stop()
                    self.app.autosave()
                    self.app.show_main_menu()
                    return
                elif kind == 'diagnostic':
                    self.html_diagnostic = str(data)
                elif kind == 'error':
                    self._html_error(str(data))
                    return
            if self.html_process.poll() is not None:
                self._html_error(self.html_diagnostic or '厨房页面已关闭，请重新进入。')
                return
            if not self.html_ready and time.monotonic() > self.html_deadline:
                self._html_error('厨房页面未能加载。请确认已安装 pywebview 和 Microsoft Edge WebView2。')
                return
            self.html_job = self.app.root.after(50, self._poll_html)

        def _complete_html(self, result):
            if self.html_completed:
                return
            quality = result.get('quality')
            if quality not in ('惊艳', '合格', '普通'):
                self._html_error('小游戏没有返回有效的完成结果。')
                return
            self.html_raw = merge_material(self.metrics, self.step, result.get('metrics', {}))
            self.html_completed = self.done = self.result_ready = True
            self.result_quality = quality
            self.result_average = {'惊艳': 3., '合格': 2., '普通': 1.}[quality]
            self.scores = [self.result_average] * 3
            self._remember_culture()
            self.metrics['buns'] = derive_buns(self.metrics)
            self._persist()
            self.result_next = self.node.get('quality_routes', {}).get(quality, {}).get('next', self.node.get('next', ''))
            self.app.apply_minigame_result(self.node, quality, self.result_average, self.scores, replay=self.replay)
            self._send_html({'kind': 'result', 'quality': quality})

        def _send_html(self, data):
            if self.html_process and self.html_process.poll() is None:
                try:
                    self.html_process.stdin.write(json.dumps(data, ensure_ascii=True) + '\n')
                    self.html_process.stdin.flush()
                except (OSError, ValueError):
                    pass

        def _persist(self):
            if not self.html_enabled:
                return super()._persist()
            self.metrics['steps'][self.step] = {
                'complete': self.html_completed, 'html': copy.deepcopy(self.html_raw),
                'quality': self.result_quality if self.html_completed else '',
            }
            self.app.state['craft_metrics'] = self.metrics
            if self.step == 'steam' and getattr(self.app, 'save_manager', None):
                self.app.state['node'] = self.app.current_node_id
                self.app.save_manager.save('auto', self.app.state)

        def render_stage(self):
            if not self.html_enabled:
                return super().render_stage()
            # The embedded page resizes itself with its Tk parent; never remount it.
            if self.html_frame:
                self.html_frame.lift()

        def render_result(self, quality, average):
            if not self.html_enabled:
                return super().render_result(quality, average)
            self.render_stage()

        def stop(self):
            if not self.html_enabled:
                return super().stop()
            self.active = False
            self._persist()
            if self.html_job:
                self.app.root.after_cancel(self.html_job)
                self.html_job = None
            self._send_html({'kind': 'close'})
            process, self.html_process = self.html_process, None
            if process:
                def reap():
                    try:
                        process.wait(timeout=4)
                    except subprocess.TimeoutExpired:
                        process.terminate()
                        process.wait()
                    for stream in (process.stdin, process.stdout, process.stderr):
                        stream.close()
                threading.Thread(target=reap, daemon=True).start()
            if self.html_frame:
                self.html_frame.destroy()
                self.html_frame = None

        def continue_story(self):
            if not self.html_enabled:
                return super().continue_story()
            next_node = self.result_next
            self.stop()
            self.app.goto(next_node)

        def _html_error(self, message):
            print('[HTML kitchen] ' + message, file=sys.stderr)
            self.stop()
            self.app.clear_canvas()
            c = self.app.canvas
            c.create_rectangle(0, 0, 1280, 720, fill='#1f2421', outline='')
            c.create_text(640, 230, text='厨房页面暂未打开', fill='#f3ebd8', font=self.app.font(24))
            c.create_text(640, 310, text=message, width=950, fill='#d4c9af', font=self.app.font(13))
            self.app.draw_button(380, 450, 240, 50, '重新进入厨房', self.start, primary=True)
            self.app.draw_button(650, 450, 240, 50, '返回主菜单', self.app.show_main_menu)

    return HtmlCookingStepMiniGame


def build_html_chapter2_class(NativeGame):
    """Share the Chapter 1 WebView transport; all Chapter 2 content lives in docs/."""
    Transport = build_html_cooking_class(NativeGame)

    class HtmlChapter2Game(NativeGame):
        chapter2 = True
        _launch_html = Transport._launch_html
        _poll_html = Transport._poll_html
        _send_html = Transport._send_html

        def __init__(self, app, node):
            super().__init__(app, node)
            self.node_id = app.current_node_id
            self.step = node.get('gameplay', 'confrontation')
            self.progress.update(copy.deepcopy(app.state.setdefault('chapter2_progress', {}).get(self.node_id, {})))
            self.html_enabled = os.environ.get('SLX_DISABLE_WEBVIEW2', '').lower() not in ('1', 'true', 'yes')
            self.html_frame = self.html_process = self.html_job = None
            self.html_queue = queue.Queue()
            self.html_ready = self.html_completed = False
            self.html_last_save = time.monotonic()
            self.active = False

        def start(self):
            if not self.html_enabled:
                return super().start()
            self.app.mode = 'minigame'
            self.app.cancel_jobs()
            self.app.clear_canvas()
            self.active = True
            self.html_frame = tk.Frame(self.app.canvas, background='#1f2421')
            self.html_frame.place(x=0, y=0, relwidth=1, relheight=1)
            tk.Label(self.html_frame, text='正在铺好外公的案台…', bg='#1f2421', fg='#f3ebd8', font=self.app.font(18)).pack(expand=True)
            self.html_frame.update_idletasks()
            try:
                self._launch_html()
            except (OSError, ValueError) as exc:
                self._html_error(str(exc))

        def _persist(self):
            if self.app.current_node_id != self.node_id:
                return
            self.app.state.setdefault('chapter2_progress', {})[self.node_id] = copy.deepcopy(self.progress)
            # GameApp.autosave historically only saves in story mode.
            self.app.state['node'] = self.node_id
            self.app.save_manager.save('auto', self.app.state)

        def _complete_html(self, data):
            if self.html_completed:
                return
            if self.node['type'] == 'confrontation':
                evidence = data.get('evidence')
                if evidence not in [item['id'] for item in self.node.get('evidence', [])]:
                    return
                self.html_completed = True
                self.stop()
                self.app.mini_game = None
                self.app.mode = 'story'
                # UI counts every wrong attempt. The native resolver applies the final one.
                accepted = evidence in [self.node.get('correct_evidence')] + self.node.get('acceptable_evidence', [])
                self.app.state.setdefault('confrontation_misses', {})[self.node_id] = 0 if accepted else 2
                self.app.state.setdefault('chapter2_progress', {}).pop(self.node_id, None)
                self.app.present_evidence(self.node, evidence)
                return
            quality = data.get('quality')
            if quality not in ('惊艳', '合格', '普通'):
                return
            self.html_completed = True
            self.stop()
            self.app.mini_game = None
            average = {'惊艳': 3., '合格': 2., '普通': 1.}[quality]
            self.app.apply_minigame_result(self.node, quality, average, [average] * 3, replay=self.replay)
            self.app.goto(self.node.get('quality_routes', {}).get(quality, {}).get('next', self.node.get('next')))
            self.app.autosave()

        def stop(self):
            if self.html_enabled:
                Transport.stop(self)
            else:
                super().stop()

        def action(self, _event=None):
            if not self.html_enabled:
                return super().action(_event)

        def render_stage(self):
            if not self.html_enabled:
                return super().render_stage()
            if self.html_frame:
                self.html_frame.lift()

        def _html_error(self, message):
            print('[Chapter 2 native fallback] ' + message, file=sys.stderr)
            self.stop()
            self.html_enabled = False
            # Reconstruct the native scene from the most recent shared save.
            NativeGame.__init__(self, self.app, self.node)
            super().start()

    return HtmlChapter2Game
