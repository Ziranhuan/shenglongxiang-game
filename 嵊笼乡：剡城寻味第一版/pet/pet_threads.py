"""宠物系统 Worker 线程 · M2。

tkinter 单线程，所有 IO（GLM 请求、edge-tts 合成、STT 上传）搬到 daemon worker 线程。
主线程通过 root.after(100, poll) 轮询输出队列，在主线程执行 on_done 回调。
"""
from __future__ import annotations

import queue
import threading
from typing import Any, Callable, Optional


class Worker:
    """单 daemon 线程 + 输入/输出双队列。"""

    def __init__(self):
        self._in_queue: "queue.Queue" = queue.Queue()
        self._out_queue: "queue.Queue" = queue.Queue()
        self._thread: "Optional[threading.Thread]" = None
        self._running = False

    def start(self):
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False
        self._in_queue.put(None)  # sentinel

    def submit(self, fn: "Callable", *args, on_done: "Optional[Callable]" = None):
        """提交任务到 worker 线程。fn 在 worker 中执行，on_done(result, err) 在主线程执行。"""
        self._in_queue.put((fn, args, on_done))

    def poll(self, root, interval_ms: int = 100):
        """主线程周期轮询输出队列。在 root.after 循环中调用。"""
        try:
            while True:
                try:
                    (on_done, result, err) = self._out_queue.get_nowait()
                except queue.Empty:
                    break
                if on_done:
                    try:
                        on_done(result, err)
                    except Exception:
                        pass
        except Exception:
            pass
        if self._running:
            root.after(interval_ms, lambda: self.poll(root, interval_ms))

    def _loop(self):
        while self._running:
            try:
                task = self._in_queue.get(timeout=0.5)
            except queue.Empty:
                continue
            if task is None:
                break
            (fn, args, on_done) = task
            try:
                result = fn(*args)
                self._out_queue.put((on_done, result, None))
            except Exception as e:
                self._out_queue.put((on_done, None, e))
