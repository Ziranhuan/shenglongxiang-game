"""将第一章脚本转换为可执行的节点图。

章节内容单独保存在 chapter1_content.py，采用接近 Ren'Py 的 label / choice / action
结构。引擎只消费这里导出的 STORY，因此下一章可以复用同一套 UI 和玩法。
"""

import copy
import re
from pathlib import Path
from typing import Any, Dict

PROJECT_ROOT = Path(__file__).resolve().parent
ASSETS_DIR = PROJECT_ROOT / "assets" / "backgrounds"
PORTRAITS_DIR = PROJECT_ROOT / "assets" / "portraits"

from chapter1_content import STORY as RAW_STORY
from chapter2_content import STORY as CHAPTER2_STORY
from chapter3_content import STORY as CHAPTER3_STORY
from chapter4_content import STORY as CHAPTER4_STORY
from chapter5_content import STORY as CHAPTER5_STORY
from chapter6_content import STORY as CHAPTER6_STORY
try:
    from engine import (
     PORTRAIT_VARIANTS, BACKGROUND_VARIANTS, BACKGROUND_FALLBACKS, EVIDENCE_ICONS)
except Exception:
    # story.py 被单独 import 时没 Tk 环境，兜底空对象
    PORTRAIT_VARIANTS = {}
    BACKGROUND_VARIANTS = {}
    BACKGROUND_FALLBACKS = {}
    EVIDENCE_ICONS = {}


DEFAULT_STATE: Dict[str, Any] = {
    "node": "c001",
    "reputation": 0,
    "craft": 0,
    "bond_qiu": 0,
    "bond_zhao": 0,
    "city_taste": 0,
    "steam": 68,
    "steam_buff": 0,
    "days_left": 7,
    "visited_nodes": [],
    "key_choice": "unset",
    "shop_policy": "unset",
    "chapter1_grade": "unset",
    "chapter2_grade": "unset",
    "trust_chongren": 0,
    "assist_mode": True,
    "text_speed": 24,
    "recipes": [],
    "evidence": [],
    "flags": [],
    "choices": {},
    "confrontation_misses": {},
    "chapter2_progress": {},
    "investigation_resume": {},
    "applied_nodes": [],
    "completed_minigames": [],
    "minigame_results": {},
    # ====== 小笼包宠物助手（M1 起接入） ======
    "pet_pos_x": 1180,        # 宠物在 1280×720 逻辑坐标（右下角）
    "pet_pos_y": 600,
    "pet_enabled": True,      # 主开关；M2 起再加 pet_voice_enabled 等
}


def portrait_info(value: str) -> tuple:
    """把脚本中的文字占位立绘拆成引擎使用的角色名和表情。

    如果 value 不包含"这里放"，说明已经是有效的角色名，直接返回原值。
    """
    if not value:
        return "", ""
    if "这里放" not in value:
        return value, ""
    text = value.strip("（）() ")
    text = text.replace("这里放", "").replace("立绘", "")
    parts = [part for part in text.split("_") if part]
    if not parts:
        return "", ""
    name = parts[0]
    aliases = {
        # ====== 主角与林家（第一章贯穿 + 第六章归来） ======
        "林小满": "小满",
        "林爷爷": "爷爷",
        "林守山": "爷爷",            # design.md 5.2 节正式名
        "外公": "爷爷",              # 章节脚本常用称呼（c004+ / 第六章）
        "外婆": "外婆",
        # ====== 第二章核心 ======
        "迟迟": "迟迟",              # design.md 5.4
        "工程师小满": "工程师小满",  # design.md 5.5 心灵对质幻影
        "祝小禾": "祝小禾",          # design.md 5.12
        "张思铭": "张思铭",          # design.md 5.3
        # ====== 第三章非遗传承人（design.md 5.7-5.8） ======
        "陈师傅": "陈师傅",          # 竹编笼圈传承人
        "王伯江": "王伯江",          # 书法落款
        "周砚": "周砚",              # 越剧唱腔
        "王家禾": "王家禾",          # 第三章伙伴
        "周奶奶": "周奶奶",          # 第三章越剧传承人
        # ====== 第四章竹编（design.md 5.6，与陈师傅不同人） ======
        "竹编爷爷": "竹编爷爷",      # 陈记竹编第三代传人
        # ====== 第五章共富园（design.md 5.9-5.10） ======
        "赵建国": "赵建国",          # 嵊味食品创始人
        "刘奶奶": "刘奶奶",          # 越剧班老姐妹
        # ====== 兼容老字段 ======
        "晨客": "顾客",
        "周师傅": "顾客",
        "唐果": "顾客",
    }
    name = aliases.get(name, name)
    emotion = parts[-1] if len(parts) > 1 else ""
    return name, emotion


def route_quality(route_name: str) -> str:
    return {"perfect": "惊艳", "pass": "合格", "miss": "普通"}.get(route_name, route_name)


def base_line(raw: Dict[str, Any]) -> Dict[str, Any]:
    portrait, parsed_emotion = portrait_info(raw.get("portrait", ""))
    emotion = raw.get("emotion", "") or parsed_emotion
    speaker = raw.get("speaker", "")
    if speaker == "旁白":
        speaker = ""
    return {
        "type": "line",
        "bg": raw.get("bg", "shop_interior"),
        "brightness": raw.get("brightness", 1.0),
        "speaker": speaker,
        "portrait": portrait,
        "emotion": emotion,
        "text": raw.get("text", ""),
    }


def convert_story(raw_story: Dict[str, Dict[str, Any]] = None) -> Dict[str, Dict[str, Any]]:
    story: Dict[str, Dict[str, Any]] = {}
    source = raw_story if raw_story is not None else RAW_STORY
    for node_id, raw in source.items():
        node = base_line(raw)
        action = raw.get("action")

        if raw.get("choices"):
            node = {
                "type": "choice",
                "bg": raw.get("bg", "shop_interior"),
                "brightness": raw.get("brightness", 1.0),
                "portrait": node["portrait"],
                "emotion": node["emotion"],
                "prompt": raw.get("text", "做出选择"),
                "context": raw.get("context", "选择会改变口碑、蒸汽值与人与人的距离。"),
                "options": [],
            }
            feedback = raw.get("feedback", "")
            for option_index, option in enumerate(raw["choices"]):
                target = option["next"]
                if feedback:
                    feedback_id = "%s__feedback_%02d" % (node_id, option_index + 1)
                    story[feedback_id] = {
                        "type": "line",
                        "bg": raw.get("bg", "shop_interior"),
                        "brightness": raw.get("brightness", 1.0),
                        "speaker": "文化札记",
                        "portrait": "",
                        "emotion": "",
                        "text": feedback,
                        "next": target,
                    }
                    target = feedback_id
                node["options"].append(
                    {
                        "id": option.get("id", option.get("next", "option")),
                        "label": option.get("text", option.get("label", "继续")),
                        "note": option.get("note", ""),
                        "next": target,
                        "effects": copy.deepcopy(option.get("effects", {})),
                        "primary": bool(option.get("primary", False)),
                    }
                )
            story[node_id] = node
            continue

        if not action:
            node["next"] = raw.get("next")
            if raw.get("effects"):
                node["effects"] = copy.deepcopy(raw["effects"])
            story[node_id] = node
            continue

        action_id = node_id + "__action"
        node["next"] = action_id
        story[node_id] = node
        action_type = action.get("type")

        if action_type == "hotspot":
            position = (742, 286) if action.get("target") == "steamer_lid" else (560, 415)
            story[action_id] = {
                "type": "hotspot",
                "bg": raw.get("bg", "shop_interior"),
                "brightness": raw.get("brightness", 1.0),
                "prompt": action.get("label", "查看线索"),
                "position": position,
                "next": raw.get("next"),
            }
        elif action_type == "minigame":
            routes = {}
            for route_name, route in action.get("routes", {}).items():
                routes[route_quality(route_name)] = {
                    "next": route.get("next"),
                    "effects": copy.deepcopy(route.get("effects", {})),
                }
            story[action_id] = {
                "type": "minigame",
                "bg": raw.get("bg", "shop_interior"),
                "difficulty": action.get("difficulty", "normal"),
                "gameplay": action.get("gameplay", "craft"),
                "game_config": copy.deepcopy(action.get("game_config", {})),
                "tutorial": action.get("id") == "tutorial_basket",
                "order_key": action.get("id", action_id),
                "order_label": {
                    "tutorial_basket": "第一步 · 和面",
                    "note_puzzle": "第二步 · 调馅",
                    "rush_order": "第四步 · 包馅",
                    "photo_order": "第三步 · 制皮",
                    "chen_order": "第五步 · 蒸制",
                    "quest1_craft": "关卡 · 找回老面引子",
                    "quest2_craft": "关卡 · 古井水",
                }.get(action.get("id"), "今日订单"),
                "quality_routes": routes,
            }
        elif action_type == "grade_check":
            grade_routes = {"high": None, "mid": None, "low": None}
            grade_effects = {"high": {}, "mid": {}, "low": {}}
            rules = action.get("rules", [])
            if rules:
                grade_routes["high"] = rules[0].get("next")
                grade_effects["high"] = copy.deepcopy(rules[0].get("effects", {}))
            if len(rules) > 1:
                grade_routes["mid"] = rules[1].get("next")
                grade_effects["mid"] = copy.deepcopy(rules[1].get("effects", {}))
            fallback = action.get("fallback", {})
            grade_routes["low"] = fallback.get("next")
            grade_effects["low"] = copy.deepcopy(fallback.get("effects", {}))
            story[action_id] = {
                "type": "grade_check",
                "grade_routes": grade_routes,
                "grade_effects": grade_effects,
                "grade_when": {
                    "high": rules[0].get("when", "") if rules else "",
                    "mid": rules[1].get("when", "") if len(rules) > 1 else "",
                    "low": fallback.get("when", ""),
                },
            }
        elif action_type == "ending":
            story[action_id] = {
                "type": "ending",
                "bg": "street",
                "quote": "老面，到底差在哪里呢？",
                "effects": copy.deepcopy(action.get("effects", {})),
                "go_next": "chapter2_teaser",
            }
        else:
            node["next"] = raw.get("next")

    # 冷开场标题卡和章末预告是引擎的演出节点，不改变原脚本的对白内容。
    story["c012"] = {
        "type": "card",
        "bg": "shop_exterior",
        "brightness": 0.72,
        "title": "嵊笼乡：剡城寻味",
        "subtitle": "第一章 · 第一笼包子",
        "next": "k001",
    }
    story["chapter2_teaser"] = {
        "type": "card",
        "bg": "ch2_title_card",
        "brightness": 0.65,
        "kicker": "第二章",
        "title": "第二章 · 会打招呼的包子",
        "subtitle": "标准之外还有温度",
        "next": "z2_001",
    }
    story["chapter2_wait"] = {
        "type": "line",
        "bg": "shop_interior",
        "brightness": 0.65,
        "speaker": "小满",
        "portrait": "小满",
        "emotion": "若有所思",
        "text": "「这不是林叔的包子。」张思铭这句话扎了一根刺。明早还要开门——外公那时候，也遇到过没人来的早晨吗？",
        "next": "z2_001",
    }
    story.update(copy.deepcopy(CHAPTER2_STORY))
    story.update(copy.deepcopy(CHAPTER3_STORY))
    story.update(copy.deepcopy(CHAPTER4_STORY))
    story.update(copy.deepcopy(CHAPTER5_STORY))
    story.update(copy.deepcopy(CHAPTER6_STORY))
    return story


def _append_art_gallery_nodes(story: "Dict[str, Dict]") -> "None":
    """遍历所有素材 PNG。对每张图，如果当前 story 里没有任何 (bg/portrait+emotion) 组合能把它渲染出来，
    就新建一个 gallery_* 节点，单独展示该素材。
    """
    if not (ASSETS_DIR.is_dir() and PORTRAITS_DIR.is_dir()):
        return

    def _resolve_bg(key: "str"):
        # 1. 默认 key.png
        if (ASSETS_DIR / (key + ".png")).exists():
            return key + ".png"
        # 2. 显式变体
        if key in BACKGROUND_VARIANTS:
            return BACKGROUND_VARIANTS[key]
        # 3. 兜底 fallback
        if key in BACKGROUND_FALLBACKS:
            fb = BACKGROUND_FALLBACKS[key]
            if (ASSETS_DIR / (fb + ".png")).exists():
                return fb + ".png"
            if fb in BACKGROUND_VARIANTS:
                return BACKGROUND_VARIANTS[fb]
        return None

    def _resolve_pt(person: "str", emo: "str"):
        variants = PORTRAIT_VARIANTS.get(person)
        if not variants:
            return None
        if emo and emo in variants:
            return variants[emo]
        return variants.get("_default")

    # 1) 先收集当前 story 已经能渲染到的文件名
    bg_rendered = set()
    pt_rendered = set()
    for node in story.values():
        if not isinstance(node, dict):
            continue
        for k in ("bg", "background", "scene"):
            key = node.get(k)
            if key:
                fname = _resolve_bg(key)
                if fname:
                    bg_rendered.add(fname)
        person = node.get("portrait")
        if person:
            emo = node.get("emotion", "")
            fname = _resolve_pt(person, emo)
            if fname:
                pt_rendered.add(fname)
    # 证据 icon 也算已接入（会在对峙界面显示）
    for fname in EVIDENCE_ICONS.values():
        if (PORTRAITS_DIR / fname).exists():
            pt_rendered.add(fname)

    # 2) 收集所有素材文件名
    bg_all = sorted({p.name for p in ASSETS_DIR.glob("*.png")})
    pt_all = sorted({p.name for p in PORTRAITS_DIR.glob("*.png")})

    # 3) 背景图：未渲染的 → 新建节点
    gallery_nodes = []
    bg_unused = [f for f in bg_all if f not in bg_rendered]
    for fname in bg_unused:
        stem = fname[:-4] if fname.endswith(".png") else fname
        # 背景节点：取默认 key = stem
        gallery_nodes.append(("bg", stem, fname, "", "", "",
                              "老巷风物：" + stem))

    # 4) 立绘：未渲染的 → 反向找 (人物, 情绪)
    pt_filename_to_keys = {}
    for person, variants in PORTRAIT_VARIANTS.items():
        for emo, fname in variants.items():
            if emo == "_default":
                continue
            pt_filename_to_keys.setdefault(fname, []).append((person, emo))
        if "_default" in variants:
            pt_filename_to_keys.setdefault(variants["_default"], []).append((person, ""))

    pt_unused = [f for f in pt_all if f not in pt_rendered]
    for fname in pt_unused:
        candidates = pt_filename_to_keys.get(fname, [])
        if not candidates:
            # 极少数文件名没进 PORTRAIT_VARIANTS（奖励图、中文命名 CG 等）。
            # 就地在该 dict 里注册为"素材赏"角色的特殊情绪，这样 PORTRAIT_VARIANTS 真正所在模块（engine）
            # 加载后会看到同一个 dict 新增了映射。
            variants = PORTRAIT_VARIANTS.setdefault("素材赏", {})
            emo = fname[:-4] if fname.endswith(".png") else fname
            variants.setdefault(emo, fname)
            variants.setdefault("_default", fname)
            # 反向索引也补上
            pt_filename_to_keys.setdefault(fname, []).append(("素材赏", emo))
            candidates = pt_filename_to_keys[fname]
        person, emo = candidates[0]
        gallery_nodes.append(("pt", "", fname, person, emo,
                              "人物画影：" + person + (
                               ("·" + emo) if emo else ""),
                              person + (" · " + emo if emo else " 全景")))

    # 5) 生成节点。每个节点 bg 用 shop_interior / 指定背景，
    #    portrait 用指定人物+情绪，text 用素材名说明。
    #    节点 ID 从 gallery_000 递增；链状 next。
    #    入口节点 ID = gallery_entry，由菜单或任意最后一个节点的 next 引入。
    total = len(gallery_nodes)
    if total == 0:
        return
    gallery_entry = "gallery_entry"
    # 先把 gallery_entry 设为第 0 个节点
    ids = []
    for i in range(total):
        nid = "gallery_%03d" % i
        ids.append(nid)
    # 找一个"自然"的入口：章 6 最后一个节点（effects）之后。
    # effects.next 已指向 z6_liu_arrive，所以我们在 gallery 末尾把 next 指回 "ending_walk"（
    # 如无）或 "main_menu" 假节点（但 engine 会在不存在时 show_main_menu）。
    # 另给 gallery 单独挂一个"画影集入口"按钮也可以，但最方便是把主菜单已有
    # 的 "画廊" 按钮在 engine 里改成直接 goto gallery_entry 即可。
    # （我们不改 engine；保持 engine 中 show_gallery 存在。）
    for i, (kind, bg_key, fname, person, emo, title, speaker_line) in enumerate(gallery_nodes):
        nid = ids[i]
        next_id = ids[i + 1] if (i + 1) < len(ids) else "gallery_close"
        node = {
         "type": "line",
         "bg": bg_key if kind == "bg" else "shop_window",
         "brightness": 0.55 if kind == "bg" else 0.7,
         "speaker": ("旁白 · " + title),
         "portrait": person if kind == "pt" else "",
         "emotion": emo if kind == "pt" else "",
         "text": ("【风物·素材展示】\n「" + title + "」\n"
                  + ("背景：" + fname if kind == "bg" else ("立绘：" + fname))),
         "next": next_id}
        story[nid] = node

    # gallery_close 节点：回到主菜单
    story["gallery_close"] = {
     "type": "line",
     "bg": "shop_interior",
     "brightness": 0.5,
     "speaker": "画影集",
     "portrait": "",
     "emotion": "",
     "text": "画影集已尽，嵊笼乡故事还在继续——点击返回，回到主菜单。",
     "next": "__menu__"}
    # 给 story 里挂一个入口节点
    story[gallery_entry] = {
     "type": "line",
     "bg": "shop_window",
     "brightness": 0.6,
     "speaker": "画影集",
     "portrait": "",
     "emotion": "",
     "text": ("—— 嵊州风物 · 人物画影 ——\n收录本作所用全部 " + str(total)
              + " 张素材。点击翻页，一一赏阅。"),
     "next": (ids[0] if ids else "gallery_close")}
    # 回链：如果 engine 中某个"结束节点" next 指向不存在的 id，
    # engine 会自动回到主菜单；我们不强制改 story 主干，直接在 engine 中
    # 提供 show_gallery 能跳 gallery_entry。


STORY = convert_story()
