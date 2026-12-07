"""嵊笼乡 · 游戏运行时检查脚本

启动游戏窗口，自动走几个关键场景并截图保存，检查真实UI渲染。
检查：主菜单、章节标题卡、对质界面、小游戏界面、存档界面、HUD等。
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

import engine
from engine import (
    GameApp,
    MiniGame,
    NoteSortMiniGame,
    RushPackMiniGame,
    PhotoLayoutMiniGame,
    TasteBalanceMiniGame,
    MINIGAME_TYPES,
)
from story import STORY

PASSED = 0
FAILURES = []
ERRORS = []


def check(name, fn):
    global PASSED
    try:
        fn()
        PASSED += 1
        print("[PASS] %s" % name)
    except Exception as e:
        FAILURES.append(name)
        ERRORS.append((name, traceback.format_exc()))
        print("[FAIL] %s - %s" % (name, e))
        print("-" * 70)


def pump(ms=0):
    root.update_idletasks()
    root.update()
    if ms:
        end = time.time() + ms / 1000.0
        while time.time() < end:
            root.update()
            time.sleep(0.005)


def capture_screenshot(filename):
    """保存当前画布快照用于人工检查。"""
    try:
        from PIL import ImageGrab
        # 获取窗口位置和大小
        x = root.winfo_rootx()
        y = root.winfo_rooty()
        w = root.winfo_width()
        h = root.winfo_height()
        if w > 100 and h > 100:
            save_path = BASE / "test_screenshots" / filename
            save_path.parent.mkdir(exist_ok=True)
            # 对tkinter窗口可能需要用Canvas的postscript，ImageGrab在无头模式可能失败
            try:
                img = ImageGrab.grab(bbox=(x, y, x + w, y + h))
                img.save(str(save_path))
                print("  [截图] %s" % save_path)
            except Exception:
                pass  # 无头环境无法截图
    except Exception:
        pass


def test_main_menu():
    """主菜单渲染。"""
    app.show_main_menu()
    pump(500)
    capture_screenshot("01_main_menu.png")


def test_chapter1_opening():
    """第一章开场+对话。"""
    app.start_new_game()
    pump(300)
    capture_screenshot("02_ch1_opening.png")
    # 推进几句对话
    for _ in range(3):
        node = app.current_node
        if node and node["type"] == "line" and app.typing:
            app.complete_typing()
        pump(100)
        if app.mode == "story" and node and node["type"] == "line":
            app.advance_story()
        pump(100)
    capture_screenshot("03_ch1_dialogue.png")


def test_minigame_craft():
    """测试制作类小游戏（直接跳到minigame节点）。"""
    # 找一个craft小游戏节点
    craft_nodes = [nid for nid, n in STORY.items()
                   if n["type"] == "minigame" and n.get("gameplay") == "craft"]
    if craft_nodes:
        app.goto(craft_nodes[0], apply_effects=False, record=False)
        pump(500)
        # 确认小游戏启动
        assert app.mini_game is not None or app.mode == "minigame", "craft minigame failed to start"
        capture_screenshot("04_craft_minigame.png")
        print("  使用小游戏节点: %s" % craft_nodes[0])


def test_minigame_note_sort():
    """乐谱/排序小游戏。"""
    nodes = [nid for nid, n in STORY.items()
             if n["type"] == "minigame" and n.get("gameplay") == "note_sort"]
    if nodes:
        app.goto(nodes[0], apply_effects=False, record=False)
        pump(500)
        capture_screenshot("05_notesort_minigame.png")
        print("  使用节点: %s" % nodes[0])


def test_investigation_ui():
    """调查场景UI。"""
    inv_nodes = [nid for nid, n in STORY.items() if n["type"] == "investigation"]
    if inv_nodes:
        # 添加调查所需的状态
        app.state.setdefault("evidence", []).append("屋檐老照片")
        app.state.setdefault("flags", []).append("第二章完成")
        app.goto(inv_nodes[0], apply_effects=False, record=False)
        pump(500)
        capture_screenshot("06_investigation.png")
        print("  使用调查节点: %s" % inv_nodes[0])


def test_confrontation_ui():
    """对质场景UI。"""
    conf_nodes = [nid for nid, n in STORY.items() if n["type"] == "confrontation"]
    if conf_nodes:
        # 添加对质所需证据
        for nid in conf_nodes:
            node = STORY[nid]
            correct = node.get("correct_evidence", "")
            if correct and correct not in app.state.get("evidence", []):
                app.state["evidence"].append(correct)
        app.goto(conf_nodes[0], apply_effects=False, record=False)
        pump(500)
        capture_screenshot("07_confrontation.png")
        print("  使用对质节点: %s" % conf_nodes[0])


def test_save_load_ui():
    """存档读档界面。"""
    app.goto("c003", apply_effects=False, record=False)
    pump(200)
    app.show_save_overlay(False)
    pump(500)
    capture_screenshot("08_save_load_ui.png")
    app.close_overlay()
    pump(100)


def test_codex_ui():
    """图鉴/配方界面。"""
    app.state.setdefault("recipes", ["第一褶·早起", "第二褶·街坊", "第三褶·日子"])
    app.state.setdefault("evidence", ["熏黑菜单碎片", "刻字伞骨", "刻字竹片·外公与爷爷的约定"])
    app.show_codex()
    pump(500)
    capture_screenshot("09_codex_ui.png")
    app.close_overlay()
    pump(100)


def test_settings_ui():
    """设置界面。"""
    app.show_settings()
    pump(500)
    capture_screenshot("10_settings_ui.png")
    app.close_overlay()
    pump(100)


def test_pause_menu():
    """暂停菜单。"""
    app.show_pause_menu()
    pump(500)
    capture_screenshot("11_pause_menu.png")
    app.close_overlay()
    pump(100)


def test_history_ui():
    """历史记录界面。"""
    app.show_history()
    pump(300)
    capture_screenshot("12_history_ui.png")
    app.close_overlay()
    pump(100)


def test_chapter_title_cards():
    """章节标题卡（teaser节点）。"""
    teaser_nodes = [nid for nid in STORY if "teaser" in nid or "_title" in nid]
    for nid in teaser_nodes[:4]:
        app.goto(nid, apply_effects=False, record=False)
        pump(400)
        capture_screenshot("titlecard_%s.png" % nid.replace(":", "_"))
    print("  检查了 %d 个章节标题卡" % min(4, len(teaser_nodes)))


def test_end_card():
    """章末卡片（end_card节点）。"""
    end_nodes = [nid for nid in STORY if nid.endswith("_end_card")]
    for nid in end_nodes:
        app.goto(nid, apply_effects=False, record=False)
        pump(400)
        capture_screenshot("endcard_%s.png" % nid)
    print("  检查了 %d 个章末卡片" % len(end_nodes))


def test_all_node_types_render():
    """遍历每种类型的节点，确保不会崩。"""
    types_tested = set()
    sample_per_type = 2
    type_counts = {}
    for nid, node in STORY.items():
        t = node["type"]
        type_counts[t] = type_counts.get(t, 0) + 1
        if t in types_tested and type_counts[t] > sample_per_type:
            continue
        try:
            app.goto(nid, apply_effects=False, record=False)
            pump(80)
            # 处理typing
            if app.typing:
                app.complete_typing()
                pump(20)
            types_tested.add(t)
            type_counts[t] = type_counts.get(t, 0) + 0  # 计数已在上面
        except Exception as e:
            raise RuntimeError("节点 %s (type=%s) 渲染失败: %s" % (nid, t, e))
    print("  覆盖节点类型: %s" % sorted(types_tested))
    print("  类型统计: %s" % type_counts)
    assert "line" in types_tested
    assert "choice" in types_tested
    assert "card" in types_tested


# ================= 主流程 =================

root = tk.Tk()
root.title("嵊笼乡·剡城寻味 - 运行时检查")
root.geometry("1280x720")

app = GameApp(root, BASE)
pump(200)

check("主菜单渲染+截图", test_main_menu)
check("第一章开场+对话截图", test_chapter1_opening)
check("章节标题卡截图", test_chapter_title_cards)
check("章末卡片截图", test_end_card)
check("所有节点类型渲染覆盖", test_all_node_types_render)
check("Craft小游戏UI截图", test_minigame_craft)
check("排序小游戏UI截图", test_minigame_note_sort)
check("调查场景UI截图", test_investigation_ui)
check("对质场景UI截图", test_confrontation_ui)
check("存档读档UI截图", test_save_load_ui)
check("图鉴界面UI截图", test_codex_ui)
check("设置界面UI截图", test_settings_ui)
check("暂停菜单UI截图", test_pause_menu)
check("历史记录UI截图", test_history_ui)


def quit_clean():
    app.on_close()

check("窗口正常关闭", quit_clean)

print("=" * 70)
print("通过 %d 项，失败 %d 项" % (PASSED, len(FAILURES)))
if FAILURES:
    print("失败项：")
    for name, err in ERRORS:
        print("  - %s" % name)
        print("    %s" % err.split("\n")[-2] if len(err.split("\n")) > 1 else err[:200])
    sys.exit(1)
print("全部通过！截图保存在 test_screenshots/ 目录")
sys.exit(0)
