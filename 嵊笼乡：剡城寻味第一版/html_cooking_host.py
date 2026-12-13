"""WebView2 subprocess. Only this process owns the browser's GUI event loop."""
from __future__ import annotations

import ctypes
from ctypes import wintypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import sys
import threading

SCENES = {'knead': '和面试玩.html', 'filling': '调馅试玩.html',
          'wrapper': '制皮试玩.html', 'pleat': '收褶试玩-视觉重做.html',
          'steam': '蒸制试玩.html'}
_output_lock = threading.Lock()


def emit(kind, data=None):
    with _output_lock:
        print(json.dumps({'kind': kind, 'data': data}, ensure_ascii=True), flush=True)


def make_page(project, config):
    if config.get('chapter2'):
        payload = json.dumps(config, ensure_ascii=True).replace('<', '\\u003c')
        return ('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
                '<meta name="viewport" content="width=device-width,initial-scale=1">'
                '<link rel="stylesheet" href="/docs/chapter2-minigames.css">'
                '<style>*{box-sizing:border-box}body{margin:0;background:#1f2421;color:#f3ebd8;'
                'font-family:Microsoft YaHei,sans-serif}main{max-width:900px;margin:auto;padding:18px 20px}'
                'nav{display:flex;justify-content:space-between;align-items:center;padding:0 20px;font-size:13px;'
                'color:#d1a44e}nav button{min-height:48px;background:none;border:0;color:#f3ebd8;padding:0 14px}'
                '@media(max-width:600px){main{padding:12px}}</style></head><body>'
                '<nav><span>第二章 · 会打招呼的包子</span><button id="desktop-menu">返回主菜单</button></nav>'
                '<main id="chapter2-host"></main><script src="/docs/chapter2-minigames.js"></script>'
                '<script>window.desktopCraftConfig=' + payload + ';</script>'
                '<script src="/docs/chapter2-desktop.js"></script></body></html>')
    source = (project / SCENES[config['step']]).read_text(encoding='utf-8')
    bootstrap = (Path(__file__).parent / 'html_cooking_bridge.js').read_text(encoding='utf-8')
    payload = json.dumps(config, ensure_ascii=True).replace('<', '\\u003c')
    source = source.replace('</head>', '<base href="/"></head>', 1)
    return source.replace('</body>', '<script>window.desktopCraftConfig=' + payload + ';</script>'
                          + '<script>' + bootstrap + '</script></body>')


def main():
    config = json.loads(sys.stdin.readline())
    project = Path(config['project'])
    page = make_page(project, config).encode('utf-8')

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            path = self.path.split('?', 1)[0]
            if path == '/':
                content, content_type = page, 'text/html; charset=utf-8'
            elif path in ('/docs/filling-minigame.js', '/docs/knead-minigame.js',
                          '/docs/chapter2-minigames.js', '/docs/chapter2-minigames.css', '/docs/chapter2-desktop.js'):
                content = (project / path.lstrip('/')).read_bytes()
                content_type = ('text/css' if path.endswith('.css') else 'text/javascript') + '; charset=utf-8'
            else:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(content)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(content)

        def log_message(self, *_args):
            pass

    server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    import webview

    class Bridge:
        def event(self, kind, data=None):
            if kind in ('ready', 'snapshot', 'complete', 'continue', 'replay', 'menu', 'error'):
                emit(kind, data)

    window = webview.create_window('嵊笼乡 · 老宅厨房',
        url=f'http://127.0.0.1:{server.server_port}/', js_api=Bridge(),
        width=config['width'], height=config['height'], min_size=(320, 300),
        hidden=True, frameless=True, easy_drag=False, shadow=False,
        background_color='#1f2421')

    def attach():
        if not window.events.loaded.wait(25):
            emit('error', '内嵌厨房窗口未能启动。')
            return
        if os.name != 'nt':
            raise RuntimeError('嵌入式厨房目前需要 Windows 和 Edge WebView2。')
        from System import Action
        user32 = ctypes.windll.user32
        user32.IsWindow.argtypes = [wintypes.HWND]
        user32.GetAncestor.argtypes = [wintypes.HWND, wintypes.UINT]
        user32.GetAncestor.restype = wintypes.HWND
        user32.ClientToScreen.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.POINT)]
        user32.GetClientRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
        user32.MoveWindow.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.BOOL]
        user32.SetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_ssize_t]
        user32.SetWindowLongPtrW.restype = ctypes.c_ssize_t
        parent = config['parent']

        def geometry():
            bounds, origin = wintypes.RECT(), wintypes.POINT()
            user32.GetClientRect(parent, ctypes.byref(bounds))
            user32.ClientToScreen(parent, ctypes.byref(origin))
            return origin.x, origin.y, bounds.right, bounds.bottom

        def embed():
            native = window.native
            native.ShowInTaskbar = False
            hwnd = native.Handle.ToInt64()
            # An owned, borderless scene follows the Tk canvas. Keeping separate
            # GUI message loops avoids cross-process SetParent focus deadlocks.
            user32.SetWindowLongPtrW(hwnd, -8, user32.GetAncestor(parent, 2))
            native.Show()
            user32.MoveWindow(hwnd, *geometry(), True)

        window.native.Invoke(Action(embed))
        hwnd = window.native.Handle.ToInt64()
        from System.Windows.Forms import Timer
        timer = Timer()
        timer.Interval = 100
        last_size = None

        def resize(_sender, _event):
            nonlocal last_size
            if not user32.IsWindow(parent):
                timer.Stop()
                window.destroy()
                return
            size = geometry()
            if size != last_size:
                user32.MoveWindow(hwnd, *size, True)
                last_size = size

        timer.Tick += resize
        window.native.Invoke(Action(timer.Start))

        for line in sys.stdin:
            command = json.loads(line)
            if command.get('kind') == 'close':
                window.destroy()
                return
            if command.get('kind') == 'result':
                window.evaluate_js('window.desktopCraftResult(' + json.dumps(command['quality']) + ')')
        window.destroy()

    def run_attach():
        try:
            attach()
        except Exception as exc:
            emit('error', str(exc))
            window.destroy()

    try:
        webview.start(run_attach, gui='edgechromium')
    finally:
        server.shutdown()


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        emit('error', str(exc))
        raise
