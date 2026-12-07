"""笼宝对话框 · M2/M3。

UI 组成（1280×720 逻辑分辨率）：
- 半透明全屏遮罩（防穿透）
- 中央对话面板（约 720×460）：标题「笼宝」+ 关闭按钮
- 笼宝说的话（多行文字气泡，自动换行）
- 输入框 + 发送按钮 + PTT 按钮（按下录音、松开识别）
- 底部提示文字（首次使用 PTT 时引导）
- 设置入口（小齿轮，跳转到设置界面）

工作流：
1. 玩家点宠物 / 按 Q 键 / HUD 按钮 → open()
2. 输入文字 → 回车或点发送 → _submit_text()
3. PTT 按下 → _start_ptt()（worker 录音）
4. PTT 松开 → _stop_ptt()（worker 识别 + 回答）
5. brain.ask() 在 worker 中执行 → on_done 在主线程更新气泡 + TTS
6. TTS 也在 worker 中合成/播放
"""
from __future__ import annotations

import time
from typing import Optional

from .pet_core import PET_NAME, PET_BUBBLE_TAG


# 布局常量（逻辑像素）
DIALOG_X = 320
DIALOG_Y = 140
DIALOG_W = 640
DIALOG_H = 440

INPUT_Y = DIALOG_Y + DIALOG_H - 64
INPUT_X = DIALOG_X + 44
INPUT_W = 360
INPUT_H = 36

SEND_X = INPUT_X + INPUT_W + 8
SEND_W = 60
PTT_X = SEND_X + SEND_W + 8
PTT_W = 92

BUBBLE_X = DIALOG_X + 40
BUBBLE_Y = DIALOG_Y + 100
BUBBLE_W = DIALOG_W - 80

SETTINGS_BTN_X = DIALOG_X + DIALOG_W - 62
SETTINGS_BTN_Y = DIALOG_Y + 18

CLOSE_BTN_X = DIALOG_X + DIALOG_W - 42
CLOSE_BTN_Y = DIALOG_Y + 18

# tag 前缀
DIALOG_TAG = "pet_dialog_root"


class PetDialog:
    """笼宝对话框门面。open()/close()/is_open 是公开接口。"""

    def __init__(self, app):
        self.app = app
        self.root = app.root

        # 依赖
        self.pet = getattr(app, "pet", None)
        self.brain = getattr(app, "pet_brain", None)
        self.worker = getattr(app, "pet_worker", None)
        self.config = getattr(app, "pet_config", None)

        # 状态
        self.is_open: bool = False
        self._ptt_recording: bool = False
        self._busy: bool = False  # 思考中（worker 还没返回）
        self._bubble_text: str = ""

        # 引导提示
        self._show_ptt_hint: bool = bool(self.config and self.config.first_run)

    # ===== 公开接口 =====

    def open(self, greeting: Optional[str] = None) -> None:
        """打开对话框。可选传入一句开场白（玩家点宠物时用）。"""
        if self.is_open:
            return
        # 工作线程未启动则启动
        if self.worker and not getattr(self.worker, "_running", False):
            try:
                self.worker.start()
                self.root.after(120, lambda: self.worker.poll(self.root, 100))
            except Exception:
                pass

        self.is_open = True
        self.app.overlay = "pet_dialog"  # 占用 overlay，让宠物 tick 隐藏 sprite
        self._render()

        if greeting:
            self._bubble_text = greeting
            self._render()
        elif not self._bubble_text:
            # 首次开场白
            greet = "嘿嘿！俺是%s，刚出笼，热乎着呢！\n有啥想问的尽管说——嵊州的小吃俺门儿清。" % PET_NAME
            self._set_bubble(greet, also_speak=False)

    def close(self) -> None:
        if not self.is_open:
            return
        self.is_open = False
        self._ptt_recording = False
        self._busy = False
        self._destroy_entry()
        try:
            self.app.canvas.delete(DIALOG_TAG)
        except Exception:
            pass
        # 释放 overlay，回到当前节点
        if self.app.overlay == "pet_dialog":
            self.app.overlay = None
            if self.app.current_node_id and self.app.mode == "story":
                try:
                    self.app.goto(self.app.current_node_id, apply_effects=False, record=False)
                except Exception:
                    pass

    def is_busy(self) -> bool:
        return self._busy

    # ===== 渲染 =====

    def _render(self) -> None:
        c = self.app.canvas
        try:
            c.delete(DIALOG_TAG)
        except Exception:
            pass

        if not self.is_open:
            return

        # 1. 半透明遮罩（点击空白处关闭）
        scrim = c.create_rectangle(0, 0, 1280, 720, fill="#0a0a08", stipple="gray50", outline="", tags=(DIALOG_TAG,))
        try:
            c.tag_bind(scrim, "<Button-1>", lambda _e: self.close(), add="+")
        except Exception:
            pass

        # 2. 面板底
        c.create_rectangle(DIALOG_X + 4, DIALOG_Y + 6, DIALOG_X + DIALOG_W + 4, DIALOG_Y + DIALOG_H + 6,
                           fill="#1a1812", outline="", tags=(DIALOG_TAG,))
        c.create_rectangle(DIALOG_X, DIALOG_Y, DIALOG_X + DIALOG_W, DIALOG_Y + DIALOG_H,
                           fill="#2a2620", outline="#7a6a3a", width=2, tags=(DIALOG_TAG,))
        # 顶部朱砂条
        c.create_rectangle(DIALOG_X, DIALOG_Y, DIALOG_X + 6, DIALOG_Y + DIALOG_H,
                           fill="#a0392c", outline="", tags=(DIALOG_TAG,))
        # 内框线
        c.create_rectangle(DIALOG_X + 12, DIALOG_Y + 12, DIALOG_X + DIALOG_W - 12, DIALOG_Y + DIALOG_H - 12,
                           outline="#4a3e28", width=1, tags=(DIALOG_TAG,))

        # 3. 标题区（主标题 + 副标题，充足间距不重叠）
        try:
            c.create_text(DIALOG_X + 44, DIALOG_Y + 34, anchor="w",
                          text=PET_NAME, fill="#e8c97a",
                          font=self.app.display_font(20, "bold"),
                          tags=(DIALOG_TAG,))
        except Exception:
            c.create_text(DIALOG_X + 44, DIALOG_Y + 34, anchor="w",
                          text=PET_NAME, fill="#e8c97a",
                          font=self.app.font(18, "bold"),
                          tags=(DIALOG_TAG,))
        # 副标题（与主标题间距 30px，避免重叠）
        c.create_text(DIALOG_X + 46, DIALOG_Y + 64, anchor="w",
                      text="笼里的话", fill="#8a7a4a",
                      font=self.app.font(12),
                      tags=(DIALOG_TAG,))
        # 标题下装饰线 + 左端朱砂标记
        line_y = DIALOG_Y + 84
        c.create_line(DIALOG_X + 40, line_y, DIALOG_X + DIALOG_W - 40, line_y,
                      fill="#4a3e28", width=1, tags=(DIALOG_TAG,))
        c.create_rectangle(DIALOG_X + 40, line_y - 3, DIALOG_X + 48, line_y + 3,
                           fill="#a0392c", outline="", tags=(DIALOG_TAG,))

        # 4. 设置入口（小齿轮占位，用文字"⚙"或"设置"）
        self._draw_small_button(SETTINGS_BTN_X - 30, SETTINGS_BTN_Y, 36, 28, "⚙",
                                self._on_click_settings, primary=False)

        # 5. 关闭按钮
        self._draw_small_button(CLOSE_BTN_X, CLOSE_BTN_Y, 28, 28, "✕",
                                self.close, primary=True)

        # 6. 笼宝说话气泡
        self._draw_bubble()

        # 7. 输入框
        self._draw_input()

        # 8. 发送按钮
        send_label = "…" if self._busy else "发送"
        self._draw_small_button(SEND_X, INPUT_Y, SEND_W, INPUT_H, send_label,
                                self._on_send, primary=True,
                                disabled=self._busy)

        # 9. PTT 按钮
        ptt_label = "🎤松" if self._ptt_recording else (
            "🎤说" if self._can_ptt() else "🎤关"
        )
        self._draw_small_button(PTT_X, INPUT_Y, PTT_W, INPUT_H, ptt_label,
                                self._on_ptt_press, primary=False,
                                disabled=(not self._can_ptt()) or self._busy)

        # 10. 底部提示（放在气泡与输入框之间的间隙中）
        hint = self._bottom_hint()
        if hint:
            c.create_text(DIALOG_X + DIALOG_W // 2, INPUT_Y - 15,
                          anchor="center", text=hint, fill="#6a5e3a",
                          font=self.app.font(9),
                          tags=(DIALOG_TAG,))

        # 11. 绑定 PTT 释放（鼠标拖出按钮也算释放）
        try:
            self.root.bind("<ButtonRelease-1>", self._on_global_release, add="+")
        except Exception:
            pass

    def _draw_small_button(self, x, y, w, h, label, command, primary=False, disabled=False):
        c = self.app.canvas
        if disabled:
            fill, outline, text_color = "#2a2620", "#4a4030", "#5a5a4a"
        elif primary:
            fill, outline, text_color = "#a0392c", "#e8c97a", "#f0e6c8"
        else:
            fill, outline, text_color = "#2a2620", "#7a6a3a", "#d8c89a"
        rect = c.create_rectangle(x, y, x + w, y + h, fill=fill, outline=outline, width=1,
                                   tags=(DIALOG_TAG,))
        text_item = c.create_text(x + w // 2, y + h // 2, text=label, fill=text_color,
                                   font=self.app.font(13 if w >= 60 else 11, "bold"),
                                   tags=(DIALOG_TAG,))
        if not disabled:
            # 直接按 item id 绑定（避免共享 tag 串扰）
            try:
                c.tag_bind(rect, "<Button-1>", lambda _e: command(), add="+")
                c.tag_bind(text_item, "<Button-1>", lambda _e: command(), add="+")
                # 悬停高亮
                def _enter(_e):
                    try:
                        c.itemconfig(rect, fill="#3a3428", outline="#e8c97a")
                        c.configure(cursor="hand2")
                    except Exception:
                        pass

                def _leave(_e):
                    try:
                        c.itemconfig(rect, fill=fill, outline=outline)
                        c.configure(cursor="arrow")
                    except Exception:
                        pass

                c.tag_bind(rect, "<Enter>", _enter, add="+")
                c.tag_bind(rect, "<Leave>", _leave, add="+")
            except Exception:
                pass

    def _draw_bubble(self) -> None:
        c = self.app.canvas
        text = self._bubble_text or "（%s 正等着你问呢…）" % PET_NAME
        color = "#2a2620" if self._bubble_text else "#7a6a4a"

        # 气泡高度 = 从标题装饰线下方到输入框上方，填满可用空间
        gap_to_input = 30
        bubble_h = INPUT_Y - BUBBLE_Y - gap_to_input
        bubble_h = max(60, bubble_h)

        # 气泡阴影
        c.create_rectangle(BUBBLE_X - 2, BUBBLE_Y - 2,
                           BUBBLE_X + BUBBLE_W + 2, BUBBLE_Y + bubble_h + 2,
                           fill="#0f0d08", outline="", tags=(DIALOG_TAG,))
        # 气泡主体
        c.create_rectangle(BUBBLE_X, BUBBLE_Y, BUBBLE_X + BUBBLE_W, BUBBLE_Y + bubble_h,
                           fill="#f5ead0", outline="#a08960", width=1,
                           tags=(DIALOG_TAG,))
        # 气泡内框细线（增加质感）
        c.create_rectangle(BUBBLE_X + 3, BUBBLE_Y + 3, BUBBLE_X + BUBBLE_W - 3, BUBBLE_Y + bubble_h - 3,
                           outline="#c4b08a", width=1, tags=(DIALOG_TAG,))
        # 气泡小尾巴
        c.create_polygon(BUBBLE_X + 36, BUBBLE_Y + bubble_h,
                         BUBBLE_X + 56, BUBBLE_Y + bubble_h,
                         BUBBLE_X + 28, BUBBLE_Y + bubble_h + 16,
                         fill="#f5ead0", outline="#a08960", tags=(DIALOG_TAG,))
        # 文字
        text_w = BUBBLE_W - 32
        c.create_text(BUBBLE_X + 16, BUBBLE_Y + 14, anchor="nw",
                       text=text, fill=color,
                       font=self.app.font(12), width=text_w,
                       justify="left", tags=(DIALOG_TAG,))

    def _draw_input(self) -> None:
        """画一个文字提示的输入区域（实际输入用 Entry widget）。"""
        c = self.app.canvas
        # 输入框背景 + 内边框
        c.create_rectangle(INPUT_X, INPUT_Y, INPUT_X + INPUT_W, INPUT_Y + INPUT_H,
                           fill="#f5ead0", outline="#a08960", width=1,
                           tags=(DIALOG_TAG,))
        c.create_rectangle(INPUT_X + 2, INPUT_Y + 2, INPUT_X + INPUT_W - 2, INPUT_Y + INPUT_H - 2,
                           outline="#c4b08a", width=1, tags=(DIALOG_TAG,))
        c.create_text(INPUT_X + 12, INPUT_Y + INPUT_H // 2, anchor="w",
                      text="（点这里输入文字，回车发送）",
                      fill="#9a8a5a", font=self.app.font(11),
                      tags=(DIALOG_TAG,))
        # 用 tkinter Entry 覆盖（半透明不行，就白底）
        try:
            import tkinter as tk
            if not hasattr(self, "_entry_var"):
                self._entry_var = tk.StringVar()
            if hasattr(self, "_entry_widget") and self._entry_widget is not None:
                try:
                    self._entry_widget.destroy()
                except Exception:
                    pass
            self._entry_widget = tk.Entry(self.root, textvariable=self._entry_var,
                                          font=("Microsoft YaHei", 12),
                                          relief="flat", bg="#f5ead0", fg="#2a2620",
                                          insertbackground="#2a2620",
                                          bd=0, highlightthickness=0)
            # 计算物理坐标
            scale = getattr(self.app.canvas, "scale_factor", 1.0) or 1.0
            px = int((INPUT_X + 10) * scale)
            py = int((INPUT_Y + 6) * scale)
            pw = int((INPUT_W - 20) * scale)
            ph = int((INPUT_H - 12) * scale)
            self._entry_widget.place(x=px, y=py, width=pw, height=ph)
            self._entry_widget.focus_set()
            self._entry_widget.bind("<Return>", lambda _e: self._on_send())
        except Exception:
            # Entry 不可用时退化为整体可点击 → 提示用 PTT
            pass

    def _destroy_entry(self) -> None:
        if hasattr(self, "_entry_widget") and self._entry_widget is not None:
            try:
                self._entry_widget.destroy()
            except Exception:
                pass
            self._entry_widget = None

    # ===== 文字发送 =====

    def _on_send(self) -> None:
        if self._busy:
            return
        text = ""
        if hasattr(self, "_entry_var"):
            try:
                text = self._entry_var.get().strip()
            except Exception:
                text = ""
        if not text:
            return
        # 清空输入
        try:
            self._entry_var.set("")
        except Exception:
            pass
        self._submit_text(text)

    def _submit_text(self, text: str) -> None:
        """提交文字到 brain，worker 线程处理后回调。"""
        if not self.brain or not self.worker:
            self._set_bubble("（%s 还没接线呢，等俺一会儿…）" % PET_NAME)
            return
        self._busy = True
        self._set_bubble("（%s 在想：%s）" % (PET_NAME, text[:30]), also_speak=False)
        self._render()

        def _do():
            return self.brain.ask(text)

        self.worker.submit(_do, on_done=self._on_brain_done)

    def _on_brain_done(self, result, err) -> None:
        """主线程回调：更新气泡 + TTS。"""
        self._busy = False
        if err or not result:
            reply = "（%s 走神了，再说一遍？）" % PET_NAME
        else:
            reply = result
        self._set_bubble(reply, also_speak=True)

    def _set_bubble(self, text: str, also_speak: bool = False) -> None:
        """更新气泡文字并重绘；also_speak=True 时触发 TTS。"""
        self._bubble_text = text
        if self.is_open:
            self._render()
        # TTS
        if also_speak and self.config and self.config.voice_enabled:
            self._speak_async(text)

    # ===== PTT 语音 =====

    def _can_ptt(self) -> bool:
        """是否能用 PTT：config 启用 + 能录音（PyAudio 可用）。"""
        if not self.config or not self.config.ptt_enabled:
            return False
        try:
            from . import pet_voice
            return pet_voice.can_record()
        except Exception:
            return False

    def _on_ptt_press(self) -> None:
        """按下 PTT 按钮：开始录音（worker 线程）。"""
        if self._busy or self._ptt_recording or not self._can_ptt():
            return
        self._ptt_recording = True
        self._set_bubble("（听着呢…松开发送）", also_speak=False)
        # 启动录音（worker 线程执行）
        from . import pet_voice

        def _do_record():
            # 录 8 秒上限，但靠 _stop 控制实际时长
            return pet_voice.record_audio(duration_sec=8.0)

        # 这里 _record_future 用一个标志位控制：录音函数本身会跑满 8s
        # 所以 PTT 松开时改用 threadless 信号——为简化：让录音跑满用户按住时长
        # 退化方案：每次按住最多 6 秒，超过自动停止
        self.worker.submit(_do_record, on_done=self._on_record_done)
        # 标记首次 PTT 完成
        if self._show_ptt_hint and self.config:
            try:
                self.config.mark_first_run_done()
            except Exception:
                pass
            self._show_ptt_hint = False

    def _on_global_release(self, _event) -> None:
        """全局鼠标释放：如果正在 PTT，标记结束（worker 录音到上限自然结束）。"""
        if self._ptt_recording:
            # 简化：依赖 worker 录音函数到时返回，这里只重置 UI
            # （更精细的方案需 PyAudio 非阻塞 + 共享 stop_flag，留待后续）
            pass

    def _on_record_done(self, wav_bytes, err) -> None:
        """录音结束（worker 返回 wav bytes）→ 识别 + 回答。"""
        self._ptt_recording = False
        if err or not wav_bytes:
            self._set_bubble("（没听到你说话呀，再试一次？或用文字也行）")
            return

        # 识别
        from . import pet_voice
        api_key = self.config.api_key if self.config else ""
        backend = self.config.get("stt_backend", "zhipu") if self.config else "zhipu"

        def _do_transcribe():
            return pet_voice.transcribe(wav_bytes, api_key, backend)

        self._busy = True
        self._set_bubble("（听出来了，俺在想…）", also_speak=False)

        def _on_transcribe(result_text, terr):
            if terr or not result_text:
                self._busy = False
                self._set_bubble("（没听清，再说一遍？或用文字输入）")
                return
            # 显示识别出的文字
            self._bubble_text = "你说：%s\n（%s 在想…）" % (result_text, PET_NAME)
            self._render()
            # 提交给 brain
            def _do_ask():
                return self.brain.ask(result_text)
            self.worker.submit(_do_ask, on_done=self._on_brain_done)

        self.worker.submit(_do_transcribe, on_done=_on_transcribe)

    # ===== TTS =====

    def _speak_async(self, text: str) -> None:
        """worker 线程合成并播放 TTS。"""
        if not self.worker:
            return
        from . import pet_voice
        voice = self.config.tts_voice if self.config else "zh-CN-XiaoyiNeural"
        cache_dir = self.app.base_dir / "saves" / "tts_cache"

        def _do():
            mp3 = pet_voice.tts_synthesize(text, voice, cache_dir)
            if mp3:
                pet_voice.play_mp3(mp3)
            return None

        self.worker.submit(_do)

    # ===== 设置入口 =====

    def _on_click_settings(self) -> None:
        """关闭对话框，跳到设置界面（笼宝分区）。"""
        self._destroy_entry()
        self.is_open = False
        self._ptt_recording = False
        self._busy = False
        try:
            self.app.canvas.delete(DIALOG_TAG)
        except Exception:
            pass
        if self.app.overlay == "pet_dialog":
            self.app.overlay = None
        # 跳到设置
        try:
            self.app.show_pet_settings()
        except Exception:
            try:
                self.app.show_settings()
            except Exception:
                pass

    def _bottom_hint(self) -> str:
        if self._busy:
            return "笼宝正在思考…"
        if self._show_ptt_hint and self._can_ptt():
            return "按住 🎤 说话，松开发送；也可以用文字输入"
        if not self._can_ptt() and self.config and not self.config.ptt_enabled:
            return "PTT 已在设置中关闭，可用文字输入"
        if not self._can_ptt():
            return "未检测到麦克风，可用文字输入"
        if self.config and not self.config.has_key:
            return "未配置 GLM API Key，使用本地知识库兜底（设置中可填）"
        return ""

    # ===== 由 engine.py 调用：节点切换时清掉气泡 =====

    def on_node_change(self, node_id: str, node: dict) -> None:
        """剧情节点切换：更新 brain 的上下文。"""
        if not self.brain:
            return
        try:
            speaker = node.get("speaker", "") or ""
            text_preview = node.get("text", "") or ""
            choice_prompt = ""
            if node.get("type") == "choice":
                choice_prompt = node.get("prompt", "")
            self.brain.set_node_context(node_id, speaker, text_preview, choice_prompt)
        except Exception:
            pass
