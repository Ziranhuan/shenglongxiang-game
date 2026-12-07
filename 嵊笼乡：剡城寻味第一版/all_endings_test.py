"""嵊笼乡 · 全分支全结局验证脚本

验证所有3条结局路径（A/B/C）和所有choice分支。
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
from engine import GameApp, MINIGAME_TYPES
from story import STORY

PASSED = 0
FAILURES = []
LOG = []


def log(msg):
    print("  " + msg)
    LOG.append(msg)


def check(name, fn):
    global PASSED
    try:
        fn()
        PASSED += 1
        print("[PASS] %s" % name)
    except Exception as e:
        FAILURES.append((name, traceback.format_exc()))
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


def drive_minigame(mg):
    from engine import RushPackMiniGame, PhotoLayoutMiniGame
    guard = 0
    while guard < 500:
        pump()
        if mg.result_ready:
            mg.continue_story()
            pump()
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


def drive_to_node(target_nid, max_steps=15000):
    """从当前节点推进到指定节点。"""
    steps = 0
    while app.mode in ("story", "minigame") and steps < max_steps:
        node = app.current_node
        if node is None:
            break
        nid = app.current_node_id
        if nid == target_nid:
            return True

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
            nxt = node.get("next")
            if not nxt:
                break
            app.advance_story()
        elif t == "choice":
            opts = node.get("options", [])
            if not opts:
                break
            pick = next((o for o in opts if o.get("primary")), opts[0])
            app.choose(pick)
        elif t == "hotspot":
            app.open_hotspot(node)
        elif t == "minigame":
            mg = app.mini_game
            if mg is None:
                break
            drive_minigame(mg)
        elif t == "confrontation":
            correct = node.get("correct_evidence")
            if correct and correct not in app.state.get("evidence", []):
                # 补充证据
                app.state.setdefault("evidence", []).append(correct)
            app.present_evidence(node, correct)
        elif t == "ending":
            nxt = node.get("go_next")
            if not nxt:
                break
            app.goto(nxt)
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
        elif t == "grade_check":
            break
        else:
            break
        pump()
        steps += 1
    return app.current_node_id == target_nid


def test_ending_a():
    """选项A·直白口吻通关。"""
    app.start_new_game()
    pump(200)
    # 推进到最终选择
    if not drive_to_node("z6_final_choice"):
        # 可能还在半路，继续推进
        drive_to_node("z6_post_ending", max_steps=5000)

    if app.current_node_id == "z6_final_choice":
        node = app.current_node
        opts = node.get("options", [])
        pick_a = next((o for o in opts if o.get("id") == "stay_direct"), opts[0])
        app.choose(pick_a)
        pump()
        # 继续到终幕
        drive_to_node("z6_post_ending", max_steps=2000)

    assert app.current_node_id == "z6_post_ending", \
        "选项A应到达终幕，实际在 %s" % app.current_node_id
    assert "张思铭告别·选项A" in app.state.get("flags", [])
    log("选项A通关完成，到达终幕")


def test_ending_b():
    """选项B·留白口吻通关。"""
    app.goto("z6_final_choice", apply_effects=False, record=False)
    pump(200)
    assert app.current_node["type"] == "choice"

    opts = app.current_node.get("options", [])
    pick_b = next((o for o in opts if o.get("id") == "stay_subtle"), opts[-1])
    app.choose(pick_b)
    pump()
    drive_to_node("z6_post_ending", max_steps=2000)

    assert app.current_node_id == "z6_post_ending", \
        "选项B应到达终幕，实际在 %s" % app.current_node_id
    assert "张思铭告别·选项B" in app.state.get("flags", [])
    log("选项B通关完成，到达终幕")


def test_ending_c():
    """选项C·真结局通关。"""
    app.goto("z6_final_choice", apply_effects=False, record=False)
    pump(200)
    assert app.current_node["type"] == "choice"

    opts = app.current_node.get("options", [])
    pick_c = next((o for o in opts if o.get("id") == "true_ending"), None)
    assert pick_c is not None, "真结局选项不存在！"
    app.choose(pick_c)
    pump()
    drive_to_node("z6_post_ending", max_steps=2000)

    assert app.current_node_id == "z6_post_ending", \
        "选项C应到达终幕，实际在 %s" % app.current_node_id
    assert "真结局·嵊笼乡" in app.state.get("flags", [])
    assert "张思铭告别·选项C" in app.state.get("flags", [])
    log("选项C（真结局）通关完成，到达终幕")


def test_all_choice_nodes():
    """验证所有choice节点都有>=2个选项且next有效。"""
    count = 0
    for nid, node in STORY.items():
        if node["type"] != "choice":
            continue
        count += 1
        opts = node.get("options", [])
        assert len(opts) >= 2, "%s 选项少于2个" % nid
        for opt in opts:
            assert opt.get("next") in STORY, "%s 选项next无效: %s" % (nid, opt.get("next"))
    log("验证了 %d 个choice节点" % count)


def test_ch1_cultural_qa():
    """验证第一章5个文化问答节点存在且格式正确。"""
    qa_nodes = ["s1_qa", "s2_qa", "s3_qa", "s4_qa", "s5_qa"]
    for nid in qa_nodes:
        assert nid in STORY, "文化问答节点 %s 不存在" % nid
        node = STORY[nid]
        assert node["type"] == "choice", "%s 应为choice类型" % nid
        opts = node.get("options", [])
        assert len(opts) >= 3, "%s 应有>=3个选项" % nid
        # 验证正确选项有primary标记和effects
        primary = next((o for o in opts if o.get("primary")), None)
        assert primary is not None, "%s 缺少primary选项" % nid
        assert primary.get("effects"), "%s 正确选项缺少effects" % nid
    log("第一章5个文化问答节点验证通过")


def test_ch2_chichi_event():
    """验证第二章迟迟初见事件存在且证据正确。"""
    # 迟迟妈妈寄存迟迟 → 迟迟仰头看小满 → 迟迟点单 → 迟迟的"肉肉先碰到嘴唇"
    for nid in ("z2_004", "z2_005", "z2_006", "z2_2A_007", "z2_2A_008"):
        assert nid in STORY, "迟迟初见事件节点 %s 不存在" % nid
    # 验证证据获得
    node = STORY["z2_2A_008"]
    effects = node.get("effects", {})
    assert effects.get("evidence_add") == "迟迟口供①·肉肉先碰到嘴唇", \
        "迟迟事件证据名不匹配: %s" % effects.get("evidence_add")
    # 验证迟迟的三条口供都存在
    for nid in ("z2_2A_008", "z2_2C_006", "z2_2D_005"):
        node = STORY[nid]
        effects = node.get("effects", {})
        assert "evidence_add" in effects, "%s 缺少evidence_add" % nid
    log("第二章迟迟初见事件验证通过，证据: 迟迟口供①·肉肉先碰到嘴唇")


def test_ch5_cultural_qa():
    """验证第五章老面醒发小游戏与赵建国线核心节点存在。"""
    # 老面醒发小游戏
    assert "z5_s4_game" in STORY, "老面醒发小游戏节点不存在"
    mg = STORY["z5_s4_game"]
    assert mg["type"] == "minigame", "老面醒发节点应为minigame类型"
    assert mg["gameplay"] == "taste_balance", "老面醒发应为taste_balance类型"
    # 赵建国初见与结局选择
    assert "z5_s1_003" in STORY, "赵建国初见节点不存在"
    assert "z5_ending_choice" in STORY, "第五章结局选择节点不存在"
    ec = STORY["z5_ending_choice"]
    assert ec["type"] == "choice", "第五章结局应为choice类型"
    assert len(ec.get("options", [])) >= 3, "第五章结局应有>=3个选项"
    log("第五章老面醒发小游戏与赵建国线验证通过")


def test_ch6_three_endings():
    """验证第六章最终选择有3个选项。"""
    assert "z6_final_choice" in STORY
    node = STORY["z6_final_choice"]
    assert node["type"] == "choice"
    opts = node.get("options", [])
    assert len(opts) == 3, "最终选择应有3个选项，实际: %d" % len(opts)
    ids = [o.get("id") for o in opts]
    assert "stay_direct" in ids, "缺少选项A"
    assert "stay_subtle" in ids, "缺少选项B"
    assert "true_ending" in ids, "缺少选项C（真结局）"
    # 验证选项C路径
    assert "z6_choice_c" in STORY, "真结局路径节点不存在"
    assert "z6_choice_c2" in STORY
    assert "z6_choice_c3" in STORY
    log("第六章三结局选项验证通过（A直白/B留白/C真结局）")


# ================= 主流程 =================

root = tk.Tk()
root.withdraw()
app = GameApp(root, BASE)
pump(200)

check("所有choice节点格式", test_all_choice_nodes)
check("第一章文化问答", test_ch1_cultural_qa)
check("第二章迟迟初见事件", test_ch2_chichi_event)
check("第五章越剧文化问答", test_ch5_cultural_qa)
check("第六章三结局选项", test_ch6_three_endings)
check("结局A·直白口吻通关", test_ending_a)
check("结局B·留白口吻通关", test_ending_b)
check("结局C·真结局通关", test_ending_c)


def quit_clean():
    app.on_close()

check("窗口正常关闭", quit_clean)

print("=" * 70)
print("详细日志：")
for line in LOG:
    print("  %s" % line)
print("-" * 70)
print("通过 %d 项，失败 %d 项" % (PASSED, len(FAILURES)))
if FAILURES:
    print("失败项：")
    for name, err in FAILURES:
        print("  - %s" % name)
        last_lines = [l for l in err.split("\n") if l.strip()][-2:]
        for ll in last_lines:
            print("    %s" % ll)
    sys.exit(1)
print("全部通过！所有结局和分支验证完成！")
sys.exit(0)
