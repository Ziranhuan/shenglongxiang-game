"""小笼包宠物助手「笼宝」· M1.5：12 张立绘 + 多视角切换 + 状态机。

设计要点：
- engine.py 仅在 GameApp.__init__ 末尾构造一次 `self.pet = PetAssistant(self)`，
  其余地方不动；宠物自我维持存在（每 80ms tick 检查并重建 sprite）。
- 仅在 `app.mode == 'story'` 且 `app.overlay is None` 时显示；进 pause/settings/
  codex 等叠层时自动隐藏。
- 立绘分两组：
    A) 3D 柔光多视角集（用户提供的素材，6 张，中文文件名）：覆盖
       idle_default / happy_boost / think_3d / wave / talk_3d / back
    B) 程序化水墨简笔兜底集（6 张 pet_xxx.png）：idle/happy/think/talk/surprised/sleepy
  按 EMOTION_MAP 顺序加载：3D 优先，缺失则程序化兜底，保证每个状态都有图。
- 状态机（M1.5 版）：
    * 默认 → idle_default（3D 左前开心）
    * 巡逻 → PATROL_POOL 5 张 3D 视角随机切（每 5-8s 换一张，让宠物"转身张望"）
    * 悬停/点击/拖拽 → happy_boost（3D 俯视举臂）
    * 玩家停留某节点 >15s（疑似卡关）→ think_3d
    * 玩家 >60s 无任何交互 → sleepy
    * 切到 type=card 节点（章节标题卡）→ surprised 1s（M4 接 on_node_change）
    * TTS 朗读（M3）→ talk_3d
    * 章节过渡（M4）→ back 1s
- 位置（pet_pos_x/y）持久化到 app.state，Ctrl+Z 回滚也能保留位置。

M2-M4 会在本文件追加：open_dialog/close_dialog/on_node_change/on_choice_made/
show_bubble 等方法。
"""
from __future__ import annotations

import math
import random
import time
from pathlib import Path
from typing import Optional, Tuple

from PIL import Image, ImageTk

# ===== 常量 =====
PET_NAME = "笼宝"              # 宠物名字（对话框标题/提示语会用）
PET_LOGICAL_SIZE = 96           # 设计参考尺寸（逻辑像素）
PET_PHYSICAL_SIZE = 192         # PhotoImage 物理像素（2x 超采样保画质）
PET_TAG = "pet_sprite"          # Canvas tag，tick 通过它找回 sprite
PET_BUBBLE_TAG = "pet_bubble"  # 预留给 M2 的对话气泡

# 逻辑分辨率（与 engine.py 的 WIDTH/HEIGHT 保持一致）
LOGICAL_WIDTH = 1280
LOGICAL_HEIGHT = 720

# 拖拽阈值（物理像素）；小于此值视为点击
CLICK_THRESHOLD_PX = 5

# 卡关/困倦时间阈值（秒）
STUCK_THRESHOLD_SEC = 15.0   # 停留某节点超过此值 → 切思考表情
IDLE_THRESHOLD_SEC = 60.0   # 无任何交互超过此值 → 切困倦表情

# ===== 立绘清单 =====
# A 组：3D 柔光多视角集（用户提供的素材，中文文件名）
SPRITE_3D = {
    "idle_default": "左前方 45° 四分之三视图（开心状态）.png",
    "happy_boost":  "俯视 45°（开心抬头，双臂举起）.png",
    "think_3d":     "右前方 45° 四分之三视图（思考状态）.png",
    "wave":         "右后方 45° 四分之三背面（回头招手）.png",
    "talk_3d":      "正侧面 90°（说话状态）.png",
    "back":         "背面视角.png",
}

# B 组：程序化水墨简笔兜底集
SPRITE_PROC = {
    "idle":      "pet_idle.png",
    "happy":     "pet_happy.png",
    "think":     "pet_think.png",
    "talk":      "pet_talk.png",
    "surprised": "pet_surprised.png",
    "sleepy":    "pet_sleepy.png",
}

# 状态 → 优选 sprite_key 顺序（先 3D 后程序化）
EMOTION_MAP = {
    "idle":      ["idle_default", "idle"],
    "happy":     ["happy_boost", "happy"],
    "think":     ["think_3d", "think"],
    "talk":      ["talk_3d", "talk"],
    "wave":      ["wave", "happy"],
    "back":      ["back", "idle"],
    "surprised": ["surprised"],
    "sleepy":    ["sleepy"],
}

# 巡逻池：5 张 3D 视角随机切（不含 back，避免显得冷漠）
PATROL_POOL = ["idle_default", "happy_boost", "think_3d", "wave", "talk_3d"]


class PetAssistant:
    """门面类。M1.5 暴露的最小公开接口：render / shutdown。"""

    # ===== 构造 =====
    def __init__(self, app):
        self.app = app
        self.root = app.root
        self.pet_dir: Path = app.base_dir / "assets" / "pet"

        # state 兜底（兼容老存档）
        st = app.state
        st.setdefault("pet_pos_x", 1180)
        st.setdefault("pet_pos_y", 600)
        st.setdefault("pet_enabled", True)

        self.pos: Tuple[float, float] = (
            float(st["pet_pos_x"]),
            float(st["pet_pos_y"]),
        )

        # 表情状态
        self._emotion = "idle"              # 当前常态 emotion
        self._temp_emotion: Optional[str] = None  # 临时 emotion（悬停/点击）
        self._temp_emotion_until: float = 0.0

        # 巡逻
        self._patrol_sprite_key: Optional[str] = None  # 当前巡逻视角
        self._patrol_until: float = 0.0

        # 玩家交互时间戳
        self._last_interaction: float = time.time()    # 鼠标移动/点击/按键
        self._last_node_change: float = time.time()    # 切换剧情节点时间

        # 拖拽中间态
        self._drag_start: Optional[Tuple[int, int]] = None
        self._drag_origin: Optional[Tuple[float, float]] = None
        self._moved: bool = False
        self._is_dragging: bool = False       # 拖拽期间强制 happy_boost

        # tick 与 sprite
        self._tick_job: Optional[str] = None
        self._sprite_id: Optional[int] = None

        # M4 自动提示
        self._hint_shown_for_node: bool = False
        self._auto_hint_job: Optional[str] = None

        # 立绘缓存
        self._photo_cache = {}              # sprite_key -> ImageTk.PhotoImage
        self._emotion_to_key = {}            # emotion -> 选中的 sprite_key
        self._has_sprites: bool = False
        self._load_sprites()

        # 启动心跳
        self._tick()

    # ===== 立绘加载 =====
    def _load_sprites(self):
        """加载所有可用立绘；按 EMOTION_MAP 顺序为每个 emotion 选第一个能加载的图。"""
        self._photo_cache.clear()
        self._emotion_to_key.clear()

        # 加载所有 12 张图（文件不存在/损坏就跳过）
        for key, filename in {**SPRITE_3D, **SPRITE_PROC}.items():
            path = self.pet_dir / filename
            try:
                if not path.exists():
                    continue
                with Image.open(str(path)) as src:
                    img = src.convert("RGBA").resize(
                        (PET_PHYSICAL_SIZE, PET_PHYSICAL_SIZE),
                        Image.LANCZOS,
                    )
                self._photo_cache[key] = ImageTk.PhotoImage(img)
            except Exception:
                continue

        # 为每个 emotion 选第一个加载成功的 sprite_key
        for emotion, candidates in EMOTION_MAP.items():
            for key in candidates:
                if key in self._photo_cache:
                    self._emotion_to_key[emotion] = key
                    break

        self._has_sprites = bool(self._emotion_to_key)

    # ===== tick 心跳 =====
    def _tick(self):
        try:
            self._tick_body()
        except Exception:
            pass
        self._tick_job = self.root.after(80, self._tick)

    def _tick_body(self):
        if not self.app.state.get("pet_enabled", True):
            self._remove_sprite()
            return
        # 仅在故事模式且无叠层时显示
        if self.app.mode != "story" or self.app.overlay is not None:
            self._remove_sprite()
            return
        if not self._has_sprites:
            return

        now = time.time()

        # 决定当前应该显示的 sprite_key
        sprite_key = self._pick_sprite_key(now)

        # 巡逻：到了换视角时间，从 PATROL_POOL 随机选一个
        # 注意：只在"非临时状态 + 非卡关 + 非困倦"时才巡逻
        if (self._is_in_default_state(now) and now > self._patrol_until):
            if PATROL_POOL:
                self._patrol_sprite_key = random.choice(PATROL_POOL)
            self._patrol_until = now + random.uniform(5.0, 8.0)

        # 巡逻位移（每 tick 0.3 逻辑像素 ≈ 4px/s，像原地踱步）
        wander_speed = 0.3
        dx = math.cos(self._wander_dir()) * wander_speed
        dy = math.sin(self._wander_dir()) * wander_speed
        x = self.pos[0] + dx
        y = self.pos[1] + dy

        # 边界约束
        x = max(60.0, min(LOGICAL_WIDTH - 60.0, x))
        y = max(60.0, min(LOGICAL_HEIGHT - 80.0, y))

        # 呼吸：y 上下 ±2px
        bob = 2.0 * math.sin(now * 2.0)

        # 持久化位置
        self.pos = (x, y)
        self.app.state["pet_pos_x"] = x
        self.app.state["pet_pos_y"] = y

        self._ensure_sprite(x, y + bob, sprite_key)

    def _wander_dir(self) -> float:
        """简化版：用当前 patrol_sprite_key 推一个稳定方向。"""
        # 让宠物根据当前视角微移：左前→向左，右后→向右... 模拟"转身张望"
        key = self._patrol_sprite_key or "idle_default"
        mapping = {
            "idle_default": 0.0,        # 向右微移
            "happy_boost":  -math.pi / 2,  # 向上微移
            "think_3d":     math.pi,    # 向左微移
            "wave":          math.pi / 2,   # 向下微移
            "talk_3d":      0.3,
        }
        return mapping.get(key, 0.0)

    def _is_in_default_state(self, now: float) -> bool:
        """是否处于"默认状态"——无临时表情、未卡关、未困倦、未拖拽。"""
        if self._is_dragging:
            return False
        if self._temp_emotion and now < self._temp_emotion_until:
            return False
        if now - self._last_node_change > STUCK_THRESHOLD_SEC:
            return False
        if now - self._last_interaction > IDLE_THRESHOLD_SEC:
            return False
        return True

    def _pick_sprite_key(self, now: float) -> Optional[str]:
        """按状态机优先级选出当前应该显示的 sprite_key。"""
        # 1. 拖拽期间：固定 happy_boost（举臂兴奋）
        if self._is_dragging:
            return self._emotion_to_key.get("happy") or self._emotion_to_key.get("idle")

        # 2. 临时表情（悬停/点击）
        if self._temp_emotion and now < self._temp_emotion_until:
            return self._emotion_to_key.get(self._temp_emotion) or self._emotion_to_key.get("idle")

        # 临时表情到期 → 清掉
        if self._temp_emotion and now >= self._temp_emotion_until:
            self._temp_emotion = None
            self._temp_emotion_until = 0.0

        # 3. 长时间无操作 → sleepy
        if now - self._last_interaction > IDLE_THRESHOLD_SEC:
            return self._emotion_to_key.get("sleepy") or self._emotion_to_key.get("idle")

        # 4. 卡关（停留 >15s）→ think
        if now - self._last_node_change > STUCK_THRESHOLD_SEC:
            return self._emotion_to_key.get("think") or self._emotion_to_key.get("idle")

        # 5. 巡逻期间 → 用巡逻视角
        if self._patrol_sprite_key and self._photo_cache.get(self._patrol_sprite_key):
            return self._patrol_sprite_key

        # 6. 默认 → idle
        return self._emotion_to_key.get("idle")

    def _ensure_sprite(self, x, y, sprite_key: Optional[str]):
        c = self.app.canvas
        photo = self._photo_cache.get(sprite_key) if sprite_key else None
        if photo is None:
            # fallback 到 idle（再不行就跳过本次 tick）
            photo = self._photo_cache.get(self._emotion_to_key.get("idle"))
            if photo is None:
                return

        if self._sprite_id is None or not self._tag_exists(PET_TAG):
            self._sprite_id = c.create_image(
                x, y, image=photo, tags=(PET_TAG,)
            )
            self._bind_events(PET_TAG)
        else:
            try:
                c.itemconfig(self._sprite_id, image=photo)
            except Exception:
                self._sprite_id = None
                return
            try:
                c.coords(PET_TAG, x, y)
            except Exception:
                pass

    def _tag_exists(self, tag) -> bool:
        try:
            return len(self.app.canvas.find_withtag(tag)) > 0
        except Exception:
            return False

    def _remove_sprite(self):
        if self._sprite_id is None and not self._tag_exists(PET_TAG):
            return
        try:
            self.app.canvas.delete(PET_TAG)
        except Exception:
            pass
        self._sprite_id = None

    # ===== 事件绑定 =====
    def _bind_events(self, tag):
        c = self.app.canvas
        try:
            c.tag_bind(tag, "<Button-1>", self._on_press, add="+")
            c.tag_bind(tag, "<B1-Motion>", self._on_drag, add="+")
            c.tag_bind(tag, "<ButtonRelease-1>", self._on_release, add="+")
            c.tag_bind(tag, "<Enter>", self._on_enter, add="+")
            c.tag_bind(tag, "<Leave>", self._on_leave, add="+")
        except Exception:
            pass

    # ===== 鼠标事件 =====
    def _on_press(self, event):
        self._drag_start = (event.x, event.y)
        self._drag_origin = self.pos
        self._moved = False
        self._is_dragging = False
        self._last_interaction = time.time()

    def _on_drag(self, event):
        if self._drag_start is None or self._drag_origin is None:
            return
        dx = event.x - self._drag_start[0]
        dy = event.y - self._drag_start[1]
        if abs(dx) + abs(dy) <= CLICK_THRESHOLD_PX:
            return
        self._moved = True
        self._is_dragging = True  # 拖拽期间强制 happy_boost
        self._last_interaction = time.time()
        # event.x/y 是物理像素，转回逻辑坐标
        scale = getattr(self.app.canvas, "scale_factor", 1.0) or 1.0
        ox, oy = self._drag_origin
        new_x = ox + dx / scale
        new_y = oy + dy / scale
        new_x = max(60.0, min(LOGICAL_WIDTH - 60.0, new_x))
        new_y = max(60.0, min(LOGICAL_HEIGHT - 80.0, new_y))
        self.pos = (new_x, new_y)
        self.app.state["pet_pos_x"] = new_x
        self.app.state["pet_pos_y"] = new_y
        try:
            self.app.canvas.coords(PET_TAG, new_x, new_y)
        except Exception:
            pass

    def _on_release(self, event):
        self._last_interaction = time.time()
        if not self._moved:
            # 视为点击：M2 起打开对话框（兜底只做"高兴一下"反馈）
            opened = False
            dialog = getattr(self.app, "pet_dialog", None)
            if dialog is not None:
                try:
                    dialog.open(greeting=None)
                    opened = True
                except Exception:
                    opened = False
            if not opened:
                self._set_temp_emotion("happy", 0.8)
        self._drag_start = None
        self._drag_origin = None
        self._is_dragging = False

    def _on_enter(self, event):
        # 悬停时短暂变高兴
        self._set_temp_emotion("happy", 0.6)
        self._last_interaction = time.time()

    def _on_leave(self, event):
        self._temp_emotion = None
        self._temp_emotion_until = 0.0

    def _set_temp_emotion(self, emo: str, duration_sec: float):
        self._temp_emotion = emo
        self._temp_emotion_until = time.time() + duration_sec

    # ===== 公开接口 =====
    def render(self):
        """供 engine.py 在 redraw_current_view 末尾调用，立即同步可见性。"""
        self._tick_body()

    def shutdown(self):
        """退出游戏前调用，取消心跳、清掉 sprite。"""
        if self._tick_job is not None:
            try:
                self.root.after_cancel(self._tick_job)
            except Exception:
                pass
            self._tick_job = None
        if self._auto_hint_job is not None:
            try:
                self.root.after_cancel(self._auto_hint_job)
            except Exception:
                pass
            self._auto_hint_job = None
        # 关掉对话框 widget
        dialog = getattr(self.app, "pet_dialog", None)
        if dialog is not None:
            try:
                dialog.close()
            except Exception:
                pass
        self._remove_sprite()

    # ===== 留给 M2-M4 的钩子（M1.5 暂不实现，但留签名避免后续改接口） =====
    def on_node_change(self, node_id: str, node: dict):
        """M4 起接入：剧情节点切换时触发主动提示、章节过渡、章节卡惊讶表情。"""
        self._last_node_change = time.time()
        self._hint_shown_for_node = False  # 重置提示触发标志

        # 章节卡 → 惊讶 1s
        if node.get("type") == "card":
            self._set_temp_emotion("surprised", 1.0)

        # 同步给对话框/brain 更新上下文
        dialog = getattr(self.app, "pet_dialog", None)
        if dialog is not None:
            try:
                dialog.on_node_change(node_id, node)
            except Exception:
                pass

        # 调度 stuck 自动提示（按 pet_hints 的 delay_sec）
        self._schedule_auto_hint(node_id, node)

    def on_choice_made(self, option: dict):
        """M4 起接入：玩家选了选项时取消 stuck 计时器；选 primary 时正反馈。"""
        self._last_node_change = time.time()
        self._hint_shown_for_node = False
        # 取消未触发的自动提示
        if self._auto_hint_job is not None:
            try:
                self.root.after_cancel(self._auto_hint_job)
            except Exception:
                pass
            self._auto_hint_job = None
        if option.get("primary"):
            self._set_temp_emotion("happy", 1.2)

    def _schedule_auto_hint(self, node_id: str, node: dict):
        """按 pet_hints 配置延迟弹软提示（不在对话框打开时弹气泡）。"""
        if self._auto_hint_job is not None:
            try:
                self.root.after_cancel(self._auto_hint_job)
            except Exception:
                pass
            self._auto_hint_job = None

        try:
            from . import pet_hints
        except Exception:
            return
        delay = pet_hints.get_hint_delay(node_id)
        if delay is None:
            return

        def _fire():
            self._auto_hint_job = None
            if self._hint_shown_for_node:
                return
            # 对话框已开就不抢戏
            dialog = getattr(self.app, "pet_dialog", None)
            if dialog is not None and dialog.is_open:
                return
            self._hint_shown_for_node = True
            text = pet_hints.get_hint_text(node_id)
            if text and dialog is not None:
                try:
                    dialog.open(greeting=text)
                except Exception:
                    pass

        self._auto_hint_job = self.root.after(int(delay * 1000), _fire)
