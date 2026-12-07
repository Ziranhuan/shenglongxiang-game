"""嵊笼乡 · 自动化冒烟测试（无头驱动）

全自动跑一遍：剧情第一章全通、四个特殊小游戏、存档读档与覆盖层 UI。
任何一步抛异常都会被记录为 Bug 并打印完整堆栈。

用法：python selftest.py
"""

import os
import sys
import time
import traceback
import tkinter as tk
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
os.chdir(BASE)

import engine  # noqa: E402
from engine import (  # noqa: E402
    GameApp,
    MiniGame,
    NoteSortMiniGame,
    RushPackMiniGame,
    PhotoLayoutMiniGame,
    TasteBalanceMiniGame,
    MINIGAME_TYPES,
)
from story import STORY  # noqa: E402

PASSED = 0
FAILURES = []


def check(name, fn):
    global PASSED
    try:
        fn()
        PASSED += 1
        print("[PASS] %s" % name)
    except Exception:
        FAILURES.append(name)
        print("[FAIL] %s" % name)
        traceback.print_exc()
        print("-" * 70)


def pump(ms=0):
    root.update_idletasks()
    root.update()
    if ms:
        end = time.time() + ms / 1000.0
        while time.time() < end:
            root.update()
            time.sleep(0.005)


# ================= 静态校验 =================

def validate_story_graph():
    known_types = {"line", "choice", "card", "hotspot", "minigame", "ending",
                   "grade_check", "confrontation", "investigation"}
    targets = set(STORY)
    missing = []
    for nid, node in STORY.items():
        t = node["type"]
        if t not in known_types:
            missing.append("%s: unknown type %s" % (nid, t))
        if t in ("line", "card", "hotspot", "minigame"):
            nxt = node.get("next")
            if nxt and nxt not in targets:
                missing.append("%s -> %s" % (nid, nxt))
        if t == "choice":
            for opt in node.get("options", []):
                if opt.get("next") not in targets:
                    missing.append("%s option -> %s" % (nid, opt.get("next")))
        if t == "investigation":
            if node.get("confrontation_next") not in targets:
                missing.append("%s confrontation -> %s" % (nid, node.get("confrontation_next")))
            for location in node.get("locations", []):
                if location.get("next") not in targets:
                    missing.append("%s location -> %s" % (nid, location.get("next")))
        if t == "minigame":
            gameplay = node.get("gameplay", "craft")
            if gameplay not in MINIGAME_TYPES:
                missing.append("%s: unknown gameplay %s" % (nid, gameplay))
            for qname, route in node.get("quality_routes", {}).items():
                if route.get("next") and route["next"] not in targets:
                    missing.append("%s route(%s) -> %s" % (nid, qname, route["next"]))
        if t == "confrontation":
            for route_key in ("success_next", "fail_next"):
                if node.get(route_key) and node[route_key] not in targets:
                    missing.append("%s %s -> %s" % (nid, route_key, node[route_key]))
            evidence_ids = {item.get("id") for item in node.get("evidence", [])}
            if node.get("correct_evidence") not in evidence_ids:
                missing.append("%s correct evidence missing: %s" % (nid, node.get("correct_evidence")))
        if t == "ending" and node.get("go_next") not in targets:
            missing.append("%s go_next -> %s" % (nid, node.get("go_next")))
        if t == "grade_check":
            for qname, route in node.get("grade_routes", {}).items():
                if route and route not in targets:
                    missing.append("%s grade(%s) -> %s" % (nid, qname, route))
    if missing:
        raise AssertionError("story graph broken:\n  " + "\n  ".join(missing[:40]))


# ================= 剧情自动推进 =================

def drive_minigame(mg, drive_after=True):
    guard = 0
    while guard < 400:
        pump()
        if mg.result_ready:
            mg.continue_story()
            pump()
            if drive_after and app.mode == "story":
                drive_story(label="after-minigame")
            return
        if isinstance(mg, RushPackMiniGame):
            mg.choose_pack_item(mg.pack_targets[mg.stage])
        elif isinstance(mg, PhotoLayoutMiniGame):
            if mg.stage == 0:
                mg.hide_photo_pattern()
            elif mg.stage == 1:
                for i in list(mg.photo_target):
                    if i not in mg.photo_selected:
                        mg.toggle_photo_cell(i)
                mg.action()
        else:
            mg.action()
        guard += 1
    raise RuntimeError("minigame %s did not finish" % type(mg).__name__)


def drive_story(max_steps=6000, label="story", stop_before=None):
    steps = 0
    while app.mode in ("story", "minigame") and steps < max_steps:
        node = app.current_node
        if node is None:
            break
        if stop_before and app.current_node_id == stop_before:
            break
        t = node["type"]
        if app.mode == "minigame":
            mg = app.mini_game
            if mg is None:
                break
            drive_minigame(mg)
            continue
        if t == "line":
            if app.typing:
                app.complete_typing()
                pump()
            nxt = node.get("next")
            if not nxt:
                break
            app.advance_story()
        elif t == "card":
            if not node.get("next"):
                break
            app.advance_story()
        elif t == "choice":
            opts = node.get("options", [])
            pick = next((o for o in opts if o.get("primary")), opts[0])
            app.choose(pick)
        elif t == "investigation":
            flags = set(app.state.get("flags", []))
            evidence = set(app.state.get("evidence", []))
            available = []
            for location in node.get("locations", []):
                complete = (
                    location.get("complete_flag") in flags
                    or location.get("complete_evidence") in evidence
                )
                unlocked = (
                    all(item in flags for item in location.get("requires_flags", []))
                    and all(item in evidence for item in location.get("requires_evidence", []))
                )
                if not complete and unlocked:
                    available.append(location)
            if available:
                app.choose_investigation_location(available[0])
            else:
                app.start_investigation_confrontation(node)
        elif t == "hotspot":
            app.open_hotspot(node)
        elif t == "minigame":
            mg = app.mini_game
            if mg is None:
                break
            drive_minigame(mg)
        elif t == "confrontation":
            app.present_evidence(node, node["correct_evidence"])
        elif t == "ending":
            nxt = node.get("go_next")
            if not nxt:
                break
            app.goto(nxt)
        elif t == "grade_check":
            break  # goto 内部已路由
        else:
            break
        pump()
        steps += 1
    if steps >= max_steps:
        raise RuntimeError("story drive hit max steps at node %s" % app.current_node_id)


# ================= 主流程 =================

root = tk.Tk()
root.withdraw()
app = GameApp(root, BASE)

check("主菜单渲染", lambda: (app.show_main_menu(), pump()))

check("剧情图静态校验", validate_story_graph)

check("第一章剧情全通（含5种小游戏+5道文化问答）", lambda: (app.start_new_game(), pump(), drive_story(label="chapter1", stop_before="chapter2_teaser")))

def verify_chapter1():
    s = app.state
    assert "第一褶·早起" in s.get("recipes", []), "recipe missing"
    assert "露馅哲学" in s.get("flags", []), "destination flag missing"
    assert app.mode == "story", "mode=%s" % app.mode
check("第一章结局结算", verify_chapter1)

check("第二章剧情推进（迟迟互动/心灵对质/双小游戏）", lambda: drive_story(label="chapter2", stop_before="chapter3_teaser"))

def verify_chapter2():
    s = app.state
    assert "第二褶·掌心" in s.get("recipes", []), "chapter2 recipe missing"
    assert "第二章完成" in s.get("flags", []), "chapter2 flag missing"
    assert "迟迟口供①·肉肉先碰到嘴唇" in s.get("evidence", []), "chichi evidence 1 missing"
    assert "迟迟口供②·味道先跑出来打招呼" in s.get("evidence", []), "chichi evidence 2 missing"
    assert "迟迟口供③·纸歪了像荡秋千" in s.get("evidence", []), "chichi evidence 3 missing"
    assert "chapter2_food_match" in s.get("completed_minigames", []), "food match minigame missing"
    assert "chapter2_steamer_rubbing" in s.get("completed_minigames", []), "steamer rubbing minigame missing"
    assert "z2_2E_round3" in s.get("visited_nodes", []), "decisive confrontation missing"
    assert "心灵对质通关" in s.get("flags", []), "spiritual confrontation completion flag missing"
    for node_id in ("z2_2A_001", "z2_2B_game", "z2_2C_003", "z2_2D_004", "z2_2E_round1"):
        assert node_id in s.get("visited_nodes", []), "chapter2 node missing: %s" % node_id
    assert int(s.get("craft", 0)) >= 4, "craft too low"
check("第二章剧情全通（迟迟互动/三轮心灵对质/双小游戏）", verify_chapter2)

def confrontation_retry_flow():
    app.start_chapter2_demo()
    for ev in ("迟迟口供①·肉肉先碰到嘴唇", "迟迟口供②·味道先跑出来打招呼", "迟迟口供③·纸歪了像荡秋千"):
        if ev not in app.state.setdefault("evidence", []):
            app.state["evidence"].append(ev)
    app.goto("z2_2E_round1", apply_effects=False, record=False)
    confrontation = app.current_node
    correct = confrontation["correct_evidence"]
    wrong = "迟迟口供③·纸歪了像荡秋千"
    for _ in range(3):
        app.present_evidence(confrontation, wrong)
    assert app.current_node_id == "z2_2E_r1_fail", "failure must lead to retry node"
    app.complete_typing()
    app.advance_story()
    assert app.current_node_id == "z2_2E_round1", "retry must return to the same round"
    app.present_evidence(confrontation, correct)
    assert app.current_node_id == "z2_2E_r1_hit", "correct evidence must advance"
check("心灵对质错误重试与正确推进", confrontation_retry_flow)

def save_load_roundtrip():
    app.goto("c003", apply_effects=False, record=False)
    app.save_slot("auto")
    app.goto("c004", apply_effects=False, record=False)
    app.load_slot("auto")
    pump()
    assert app.mode == "story", "load should return to story"
    assert app.current_node_id == "c003", "story node not restored"
check("剧情存档/读档往返", save_load_roundtrip)

def overlays():
    # 剧情覆盖层
    app.goto("c001", apply_effects=False, record=False)
    pump()
    app.show_codex()
    pump()
    app.show_history()
    pump()
    app.show_save_overlay(False)
    pump()
    app.show_save_overlay(True)
    pump()
    app.show_settings()
    pump()
    app.show_pause_menu()
    pump()
    app.close_overlay()
    pump()
    # 回退
    app.snapshot()
    app.state["reputation"] = 42
    app.rollback()
    assert app.state["reputation"] != 42 or app.rollback_stack == [], "rollback failed"
    app.redraw_current_view()
    pump()
    app.show_main_menu()
    pump()
check("覆盖层 UI（图鉴/历史/存读档/设置/暂停/回退/重绘）", overlays)

def minigames_standalone():
    base = {
        "type": "minigame",
        "gameplay": "craft",
        "difficulty": "normal",
        "order_key": "selftest",
        "order_label": "自测",
        "quality_routes": {q: {"next": "chapter2_wait", "effects": {}} for q in ("惊艳", "合格", "普通")},
        "next": "chapter2_wait",
        "rewards": {},
    }
    app.mode = "story"
    for gameplay, cls in MINIGAME_TYPES.items():
        node = dict(base, gameplay=gameplay, order_key="selftest_" + gameplay)
        mg = cls(app, node)
        mg.start()
        pump()
        assert app.mode == "minigame", "minigame %s failed to start" % gameplay
        # 完成并继续（drive_minigame 内部在 result_ready 后调用 continue_story；
        # 未完成会抛 RuntimeError；独立驱动不推进后续剧情，避免卷入第二章调查/对质依赖）
        drive_minigame(mg, drive_after=False)
        assert app.state.get("minigame_results", {}).get("selftest_" + gameplay), \
            "minigame %s result not recorded" % gameplay
        pump()
check("五种小游戏独立驱动", minigames_standalone)

def quit_clean():
    app.on_close()

check("窗口正常关闭", quit_clean)

print("=" * 70)
print("通过 %d 项，失败 %d 项" % (PASSED, len(FAILURES)))
if FAILURES:
    print("失败项：")
    for name in FAILURES:
        print("  - %s" % name)
    sys.exit(1)
print("全部通过！")
sys.exit(0)
