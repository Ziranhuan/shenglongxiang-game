"""Isolated Tk/WebView2 driver for the shipped Chapter 1 pleating route."""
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

commands = queue.Queue()
def read_commands():
    for line in sys.stdin:
        commands.put(json.loads(line))
threading.Thread(target=read_commands, daemon=True).start()
root = tk.Tk()
temp = tempfile.TemporaryDirectory(prefix='slx-pleat-')
app = GameApp(root, GAME, Path(temp.name))
root.attributes('-fullscreen', False)
root.geometry('1280x720+40+40')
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
        app.goto('s4_game__action')
    elif action == 'restore':
        saved = copy.deepcopy(app.state)
        app._clear_play_session()
        app.state = saved
        app.goto('s4_game__action')
    elif action == 'close':
        app.on_close()
        return {'closed': True}
    return status()

def poll():
    while not commands.empty():
        command = commands.get_nowait()
        try:
            print(json.dumps({'id': command['id'], 'data': execute(command)}), flush=True)
        except Exception as exc:
            print(json.dumps({'id': command['id'], 'error': str(exc)}), flush=True)
        if command['action'] == 'close':
            return
    root.after(30, poll)

root.after(30, poll)
print(json.dumps({'ready': True}), flush=True)
root.mainloop()
temp.cleanup()
