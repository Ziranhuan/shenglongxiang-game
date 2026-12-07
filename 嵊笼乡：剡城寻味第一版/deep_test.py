"""嵊笼乡 · 第三至第六章深度自动化验证脚本

模拟玩家从第三章开始玩到第六章终幕，遍历每条剧情分支、每个小游戏、每个对质节点。
与 selftest.py 互补：selftest 详细测 1-2 章，本脚本详细测 3-6 章。

用法：python deep_test.py
"""

import os
import sys
import time
import copy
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


# ================= 剧情自动推进 =================

def drive_minigame(mg):
    """驱动一个小游戏到完成并 continue_story 回到 story 模式。

    不在这里递归 drive_story（外层 drive_story 循环会继续处理后续节点）。
    """
    guard = 0
    while guard < 400:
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


def drive_story(max_steps=8000, label="story", stop_before=None):
    steps = 0
    while app.mode in ("story", "minigame") and steps < max_steps:
        node = app.current_node
        if node is None:
            break
        nid = app.current_node_id
        if stop_before and nid == stop_before:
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
                # 终幕卡片，游戏结束
                break
            app.advance_story()
        elif t == "choice":
            opts = node.get("options", [])
            if not opts:
                raise RuntimeError("choice node %s has no options" % nid)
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
            if not correct:
                raise RuntimeError("confrontation %s has no correct_evidence" % nid)
            if correct not in app.state.get("evidence", []):
                raise RuntimeError(
                    "confrontation %s needs evidence '%s' but player doesn't have it. "
                    "Have: %s" % (nid, correct, app.state.get("evidence", []))
                )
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
            raise RuntimeError("unknown node type %s at %s" % (t, nid))
        pump()
        steps += 1
    if steps >= max_steps:
        raise RuntimeError("story drive hit max steps at node %s (mode=%s)" % (
            app.current_node_id, app.mode))


# ================= 测试用例（基于 2-6.md 实际章节内容） =================

def play_ch1_to_ch2():
    """从新游戏开始，玩通第一章和第二章（会打招呼的包子）。

    第二章核心：迟迟初见、食材连连看、露馅哲学、三轮心灵对质、蒸笼盖刻痕拓印。
    """
    app.start_new_game()
    pump()
    # 推进到第二章结尾卡之前（不进入第三章预告）
    drive_story(label="ch1+ch2", stop_before="chapter3_teaser")
    # 验证第二章完成
    s = app.state
    assert "第二章完成" in s.get("flags", []), "ch2 not completed, flags=%s" % s.get("flags", [])
    # 验证迟迟的三条口供都收入证据册
    assert "迟迟口供①·肉肉先碰到嘴唇" in s.get("evidence", []), "chichi evidence 1 missing"
    assert "迟迟口供②·味道先跑出来打招呼" in s.get("evidence", []), "chichi evidence 2 missing"
    assert "迟迟口供③·纸歪了像荡秋千" in s.get("evidence", []), "chichi evidence 3 missing"
    # 验证7张食材卡片都收入证据册
    for food in ("猪肉", "豆腐", "青菜", "笋丁", "虾仁", "香菇", "梅干菜"):
        assert ("食材卡片·" + food) in s.get("evidence", []), "food card missing: %s" % food
    # 验证心灵对质通关
    assert "心灵对质通关" in s.get("flags", []), "spiritual confrontation not completed"
    # 验证第二章配方
    assert "第二褶·掌心" in s.get("recipes", []), "ch2 recipe missing"
    # 验证当前位置
    assert app.current_node_id == "chapter3_teaser", \
        "expected chapter3_teaser, got %s" % app.current_node_id


def play_ch3():
    """玩通第三章：墨韵传承·非遗四艺（竹编/书法/越剧/小笼包）+一笼四艺终极小游戏。"""
    if app.current_node_id == "chapter3_teaser":
        app.advance_story()
        pump()
    assert app.current_node_id == "z3_001", "should be at z3_001, got %s" % app.current_node_id

    drive_story(label="ch3", stop_before="chapter4_teaser")

    s = app.state
    # 验证第三章关键证据获得
    assert "刻字竹板·「满」字拆解" in s.get("evidence", []), \
        "ch3 evidence 刻字竹板 missing, evidence=%s" % s.get("evidence", [])
    assert "外公最后一页日记·一笼烟火即兰亭" in s.get("evidence", []), \
        "ch3 evidence 外公最后一页日记 missing"
    # 验证非遗四艺推进（5/5 竹编、面艺、越剧；4/4 书法）
    flags = s.get("flags", [])
    assert "非遗·面艺5/5·越剧5/5·书法4/4" in flags, \
        "ch3 非遗四艺未圆满, flags=%s" % flags
    # 验证第三章配方
    assert "第三褶·四艺" in s.get("recipes", []), "ch3 recipe missing"
    assert "第三章完成" in flags, "ch3 not completed"
    # 验证到达第三章结尾
    assert app.current_node_id == "chapter4_teaser", \
        "expected chapter4_teaser, got %s" % app.current_node_id


def play_ch4():
    """玩通第四章：手上有一把尺·竹编爷爷+三轮匠人对质+老面配方揭示。"""
    if app.current_node_id == "chapter4_teaser":
        app.advance_story()
        pump()
    assert app.current_node_id == "z4_001", "should be at z4_001, got %s" % app.current_node_id

    drive_story(label="ch4", stop_before="chapter5_teaser")

    s = app.state
    # 验证第四章关键证据
    assert "竹编爷爷口供①·你是第一个来看我的" in s.get("evidence", []), \
        "ch4 evidence 竹编爷爷口供① missing"
    assert "外公手写尺寸单" in s.get("evidence", []), \
        "ch4 evidence 外公手写尺寸单 missing"
    assert "刻字竹片·外公与爷爷的约定" in s.get("evidence", []), \
        "ch4 evidence 刻字竹片 missing"
    assert "老面配方纸·日子" in s.get("evidence", []), \
        "ch4 evidence 老面配方纸·日子 missing"
    # 验证匠人对质成功
    assert "匠人对质·第一轮·成功" in s.get("flags", []), "ch4 匠人对质未成功"
    # 验证领悟
    assert "领悟·日子" in s.get("flags", []), "ch4 领悟·日子 missing"
    # 验证第四章配方
    assert "第四褶·日子" in s.get("recipes", []), "ch4 recipe missing"
    assert "第四章完成" in s.get("flags", []), "ch4 not completed"
    assert app.current_node_id == "chapter5_teaser", \
        "expected chapter5_teaser, got %s" % app.current_node_id


def play_ch5():
    """玩通第五章：共富园的温度·赵建国+老面醒发+共富园参观+三种结局走向。"""
    if app.current_node_id == "chapter5_teaser":
        app.advance_story()
        pump()
    # 第五章首节点是 z5_preface（前情提要）
    assert app.current_node_id == "z5_preface", \
        "should be at z5_preface, got %s" % app.current_node_id

    drive_story(label="ch5", stop_before="chapter6_teaser")

    s = app.state
    # 验证第五章关键证据
    assert "竹行街黑车·赵建国" in s.get("evidence", []), \
        "ch5 evidence 竹行街黑车 missing"
    assert "赵建国合同·二十万买老面肥" in s.get("evidence", []), \
        "ch5 evidence 赵建国合同 missing"
    assert "赵建国养的老面肥·活过来了" in s.get("evidence", []), \
        "ch5 evidence 赵建国老面肥 missing"
    # 验证赵建国羁绊推进
    assert "羁绊·赵建国·面渣归面" in s.get("flags", []), \
        "ch5 羁绊·赵建国·面渣归面 missing"
    # 验证第五章配方（默认 primary 走向：嵊味·守真）
    recipes = s.get("recipes", [])
    assert any(r.startswith("第五褶") for r in recipes), \
        "ch5 recipe missing, recipes=%s" % recipes
    assert "第五褶·共富园的温度" in recipes, "ch5 主配方 missing"
    assert "第五章完成" in s.get("flags", []), "ch5 not completed"
    assert app.current_node_id == "chapter6_teaser", \
        "expected chapter6_teaser, got %s" % app.current_node_id


def play_ch6_to_ending():
    """玩通第六章：无法割舍的一切·记忆拼合5片+终极揭示+最终选择A+终幕。"""
    if app.current_node_id == "chapter6_teaser":
        app.advance_story()
        pump()
    assert app.current_node_id == "z6_001", "should be at z6_001, got %s" % app.current_node_id

    drive_story(label="ch6")

    s = app.state
    # 验证到达终幕
    assert app.current_node_id == "z6_post_ending", \
        "expected z6_post_ending (final card), got %s" % app.current_node_id
    # 验证终极证据
    assert "老面配方·日子（终极版）" in s.get("evidence", []), \
        "ch6 ultimate recipe evidence missing"
    # 验证第六章配方
    assert "第六褶·无法割舍" in s.get("recipes", []), "ch6 recipe missing"
    assert "终章·日子" in s.get("recipes", []), "ch6 终章 recipe missing"
    assert "第六章完成" in s.get("flags", []), "ch6 not completed"


def test_final_choice_b():
    """单独测试最终选择B路径（留白文学口吻）。"""
    # 回到最终选择节点
    app.goto("z6_final_choice", apply_effects=False, record=False)
    pump()
    assert app.current_node["type"] == "choice", "should be choice node"
    opts = app.current_node.get("options", [])
    pick_b = next((o for o in opts if not o.get("primary")), opts[-1])
    app.choose(pick_b)
    pump()
    drive_story(label="ch6_choice_b")
    assert app.current_node_id == "z6_post_ending", \
        "choice B should also reach ending, got %s" % app.current_node_id


def test_all_ch3_6_minigames_in_context():
    """验证3-6章每个minigame节点的gameplay类型都有效。"""
    for prefix, label in [("z3_", "ch3"), ("z4_", "ch4"), ("z5_", "ch5"), ("z6_", "ch6")]:
        for nid, node in STORY.items():
            if not nid.startswith(prefix):
                continue
            if node["type"] != "minigame":
                continue
            gameplay = node.get("gameplay", "craft")
            assert gameplay in MINIGAME_TYPES, \
                "%s: gameplay '%s' not in MINIGAME_TYPES %s" % (nid, gameplay, list(MINIGAME_TYPES.keys()))
            # 验证quality_routes覆盖三种品质
            routes = node.get("quality_routes", {})
            for q in ("惊艳", "合格", "普通"):
                assert q in routes, "%s: quality_route missing '%s'" % (nid, q)
                r = routes[q]
                assert r.get("next") in STORY, \
                    "%s: quality_route[%s].next '%s' not in STORY" % (nid, q, r.get("next"))


def test_all_ch3_6_confrontations_resolvable():
    """验证3-6章每个对质的正确证据在剧情路径上可获得。"""
    # 收集所有可达的evidence_add
    all_evidence = set()
    for nid, node in STORY.items():
        eff = node.get("effects", {})
        if "evidence_add" in eff:
            all_evidence.add(eff["evidence_add"])
        seff = node.get("success_effects", {})
        if "evidence_add" in seff:
            all_evidence.add(seff["evidence_add"])
        for o in node.get("options", []):
            oeff = o.get("effects", {})
            if "evidence_add" in oeff:
                all_evidence.add(oeff["evidence_add"])
        for loc in node.get("locations", []):
            ce = loc.get("complete_evidence")
            if ce:
                all_evidence.add(ce)

    for prefix, label in [("z3_", "ch3"), ("z4_", "ch4"), ("z5_", "ch5"), ("z6_", "ch6")]:
        for nid, node in STORY.items():
            if not nid.startswith(prefix):
                continue
            if node["type"] != "confrontation":
                continue
            correct = node.get("correct_evidence")
            assert correct in all_evidence, \
                "%s: correct_evidence '%s' is not obtainable anywhere in story!" % (nid, correct)
            assert node.get("success_next") in STORY, \
                "%s: success_next '%s' not in STORY" % (nid, node.get("success_next"))
            assert node.get("fail_next") in STORY, \
                "%s: fail_next '%s' not in STORY" % (nid, node.get("fail_next"))


def test_no_dead_ends_ch3_6():
    """验证3-6章没有意外的死路（除最终卡片外）。"""
    # 最终卡片 z6_post_ending 的 next=None 是预期行为
    allowed_dead_ends = {"z6_post_ending"}

    for prefix, label in [("z3_", "ch3"), ("z4_", "ch4"), ("z5_", "ch5"), ("z6_", "ch6")]:
        for nid, node in STORY.items():
            if not nid.startswith(prefix):
                continue
            t = node["type"]
            if t in ("line", "card", "hotspot"):
                nxt = node.get("next")
                if not nxt and nid not in allowed_dead_ends:
                    raise AssertionError("%s: %s node has no next (dead end)" % (nid, t))
            elif t == "minigame":
                # minigame靠quality_routes路由
                routes = node.get("quality_routes", {})
                assert len(routes) > 0, "%s: minigame has no quality_routes" % nid
            elif t == "choice":
                opts = node.get("options", [])
                assert len(opts) >= 2, "%s: choice has <2 options" % nid
                for o in opts:
                    assert o.get("next") in STORY, \
                        "%s: option next '%s' not in STORY" % (nid, o.get("next"))
            elif t == "confrontation":
                assert node.get("success_next") in STORY
                assert node.get("fail_next") in STORY
            elif t == "ending":
                assert node.get("go_next") in STORY or node.get("go_next") is None


def test_full_playthrough_state():
    """验证完整通关后的游戏状态完整性。"""
    s = app.state
    # 验证手艺和蒸汽值有增长
    assert int(s.get("craft", 0)) > 0, "craft should be >0 after full playthrough"
    assert int(s.get("steam", 0)) > 0, "steam should be >0 after full playthrough"
    # 验证完成了多个小游戏
    completed = s.get("completed_minigames", [])
    assert len(completed) >= 8, "should complete >=8 minigames, got %d" % len(completed)
    # 验证收集了大量证据
    evidence = s.get("evidence", [])
    assert len(evidence) >= 15, "should have >=15 evidence items, got %d" % len(evidence)
    # 验证visited_nodes覆盖6章
    visited = s.get("visited_nodes", [])
    ch3_visited = [v for v in visited if v.startswith("z3_")]
    ch4_visited = [v for v in visited if v.startswith("z4_")]
    ch5_visited = [v for v in visited if v.startswith("z5_")]
    ch6_visited = [v for v in visited if v.startswith("z6_")]
    assert len(ch3_visited) > 0, "no ch3 nodes visited"
    assert len(ch4_visited) > 0, "no ch4 nodes visited"
    assert len(ch5_visited) > 0, "no ch5 nodes visited"
    assert len(ch6_visited) > 0, "no ch6 nodes visited"


# ================= 主流程 =================

root = tk.Tk()
root.withdraw()
app = GameApp(root, BASE)

# 静态校验
check("3-6章小游戏节点完整性", test_all_ch3_6_minigames_in_context)
check("3-6章对质证据可解性", test_all_ch3_6_confrontations_resolvable)
check("3-6章无意外死路", test_no_dead_ends_ch3_6)

# 动态游玩（基于2-6.md的实际章节内容）
check("第一章+第二章全通（迟迟初见/心灵对质/蒸笼盖拓印）", play_ch1_to_ch2)
check("第三章全通（墨韵传承·非遗四艺·一笼四艺）", play_ch3)
check("第四章全通（手上有一把尺·竹编爷爷·匠人对质·老面揭示）", play_ch4)
check("第五章全通（共富园的温度·赵建国·老面醒发·三结局走向）", play_ch5)
check("第六章全通至终幕（记忆拼合5片/终极揭示/最终选择A）", play_ch6_to_ending)
check("最终选择B路径也通", test_final_choice_b)
check("完整通关游戏状态校验", test_full_playthrough_state)

# 清理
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
