"""Isolated production Tk/WebView2 steam route with disposable saves."""
import copy
import json
from pathlib import Path
import queue
import sys
import tempfile
import threading
import tkinter as tk

GAME = Path(__file__).resolve().parents[1] / '嵊笼乡：剡城寻味第一版'
sys.path.insert(0, str(GAME))
from engine import GameApp, DEFAULT_STATE
from chapter1_cooking import fresh_metrics

commands = queue.Queue()
def read_commands():
    for line in sys.stdin:
        commands.put(json.loads(line))
threading.Thread(target=read_commands, daemon=True).start()
root = tk.Tk()
temp = tempfile.TemporaryDirectory(prefix='slx-steam-')
app = GameApp(root, GAME, Path(temp.name))
root.attributes('-fullscreen', False)
root.geometry('1280x800+40+40')
app.state = copy.deepcopy(DEFAULT_STATE)
app.state['pet_enabled'] = False
if app.pet:
    app.pet.shutdown()

def status():
    game = app.mini_game
    return {'node': app.current_node_id, 'state': app.state,
            'ready': bool(getattr(game, 'html_ready', False)),
            'completed': bool(getattr(game, 'html_completed', False)),
            'webview': bool(getattr(game, 'html_enabled', False))}

def execute(command):
    action = command['action']
    if action == 'start':
        app._clear_play_session()
        material = fresh_metrics()
        material['batch'].update(doughBalance=-.12, doughSmooth=.91,
                                 soyDose=1.0, wineDose=.55, fillingBind=.88)
        material['hero'].update(wrapperEdge=[.45]*8,
            wrapperHoles=[{'angle': .8, 'size': .06, 'patched': True}],
            pleatClosed=[1]*22, pleatEvenness=.87, seal=1)
        app.state['craft_metrics'] = material
        app.goto('s5_game__action')
    elif action == 'restore':
        saved = copy.deepcopy(app.state)
        app._clear_play_session()
        app.state = saved
        app.goto('s5_game__action')
    elif action == 'close':
        app.on_close()
        return {'closed': True}
    return status()

def poll():
    while not commands.empty():
        c = commands.get_nowait()
        try:
            print(json.dumps({'id': c['id'], 'data': execute(c)}), flush=True)
        except Exception as exc:
            print(json.dumps({'id': c['id'], 'error': str(exc)}), flush=True)
        if c['action'] == 'close':
            return
    root.after(30, poll)

root.after(30, poll)
print(json.dumps({'ready': True}), flush=True)
root.mainloop()
temp.cleanup()
