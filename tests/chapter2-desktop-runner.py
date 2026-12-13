"""Real Tk/WebView2 integration driver. Uses isolated saves; never touches player saves."""
import copy
import json
import os
from pathlib import Path
import queue
import sys
import tempfile
import threading
import tkinter as tk

GAME = Path(__file__).resolve().parents[1] / '嵊笼乡：剡城寻味第一版'
sys.path.insert(0, str(GAME))
from engine import GameApp, DEFAULT_STATE

commands = queue.Queue()
def read_commands():
    for line in sys.stdin:
        commands.put(json.loads(line))
threading.Thread(target=read_commands, daemon=True).start()
root = tk.Tk()
temp = tempfile.TemporaryDirectory(prefix='slx-chapter2-')
app = GameApp(root, GAME, Path(temp.name))
root.attributes('-fullscreen', False)
root.geometry('1280x720+40+40')
app.state = copy.deepcopy(DEFAULT_STATE)
app.state['pet_enabled'] = False
if app.pet:
    app.pet.shutdown()

def status():
    game = app.mini_game
    return {'node': app.current_node_id, 'state': app.state, 'mode': app.mode,
            'ready': bool(getattr(game, 'html_ready', False)),
            'webview': bool(getattr(game, 'html_enabled', False)),
            'progress': getattr(game, 'progress', None)}

def execute(command):
    action = command['action']
    if action == 'goto':
        app._clear_play_session()
        app.goto(command['node'])
    elif action == 'resume':
        app._clear_play_session()
        app.state = app.save_manager.load('auto')['state']
        app.goto(app.state['node'])
    elif action == 'resize':
        root.geometry(command['size'] + '+40+40')
    elif action == 'advance':
        app.advance_story()
    elif action == 'close':
        app.on_close()
        return {'closed': True}
    return status()

def poll():
    while not commands.empty():
        command = commands.get_nowait()
        try:
            data = execute(command)
            print(json.dumps({'id': command['id'], 'data': data}, ensure_ascii=True), flush=True)
        except Exception as exc:
            print(json.dumps({'id': command['id'], 'error': str(exc)}), flush=True)
        if command['action'] == 'close':
            return
    root.after(30, poll)

root.after(30, poll)
print(json.dumps({'ready': True}), flush=True)
root.mainloop()
temp.cleanup()
