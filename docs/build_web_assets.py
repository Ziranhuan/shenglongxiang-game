from __future__ import annotations

import json
import copy
import subprocess
import sys
from pathlib import Path
from PIL import Image

DOCS_DIR = Path(__file__).resolve().parent
REPO_ROOT = DOCS_DIR.parent
GAME_DIR = REPO_ROOT / "嵊笼乡：剡城寻味第一版"
ASSETS_IN = GAME_DIR / "assets"
ASSETS_OUT = DOCS_DIR / "assets"
DATA_OUT = DOCS_DIR / "data"

BG_SPECS = {
    "shop_exterior": ("backgrounds/shop_exterior.png", "bg_shop_exterior.webp"),
    "shop_interior": ("backgrounds/shop_interior.png", "bg_shop_interior.webp"),
    "food_craft": ("backgrounds/food_craft.png", "bg_food_craft.webp"),
    "street": ("backgrounds/street.png", "bg_street.webp"),
    "ch2_title_card": ("backgrounds/ch2_title_card.png", "bg_ch2_title.webp"),
    "opera_stage": ("backgrounds/opera_stage.png", "bg_opera_stage.webp"),
    "steamer_marking": ("backgrounds/steamer_marking.png", "bg_steamer_marking.webp"),
}

PORTRAIT_SPECS = [
    ("portraits/lin_xiaoman_normal.png", "p_xm_normal.webp"),
    ("portraits/lin_xiaoman_roll_sleeves.png", "p_xm_roll.webp"),
    ("portraits/lin_xiaoman_confused.png", "p_xm_confused.webp"),
    ("portraits/lin_xiaoman_determined.png", "p_xm_determined.webp"),
    ("portraits/lin_xiaoman_side.png", "p_xm_side.webp"),
    ("portraits/lin_xiaoman_alone.png", "p_xm_alone.webp"),
    ("portraits/林小满专注.png", "p_xm_focused.webp"),
    ("portraits/林小满松气.png", "p_xm_sigh.webp"),
    ("portraits/林小满若有所思.png", "p_xm_ponder.webp"),
    ("portraits/林小满思索.png", "p_xm_think.webp"),
    ("portraits/林小满权衡.png", "p_xm_weigh.webp"),
    ("portraits/林小满迟疑.png", "p_xm_hesitate.webp"),
    ("portraits/林小满低头.png", "p_xm_headdown.webp"),
    ("portraits/林小满认真.png", "p_xm_serious.webp"),
    ("portraits/林小满歉意.png", "p_xm_apology.webp"),
    ("portraits/林小满看面团.png", "p_xm_dough.webp"),
    ("portraits/qiu_apo_pingjing.png", "p_grandma_phone.webp"),
    ("portraits/学生剪影.png", "p_zhang_enter.webp"),
    ("portraits/意外剪影.png", "p_zhang_surprise.webp"),
    ("portraits/认真剪影.png", "p_zhang_serious.webp"),
    ("portraits/期待剪影.png", "p_zhang_ask.webp"),
]

PET_SPECS = [
    ("pet/左前方 45° 四分之三视图（开心状态）.png", "pet_happy.webp"),
    ("pet/俯视 45°（开心抬头，双臂举起）.png", "pet_cheer.webp"),
    ("pet/右前方 45° 四分之三视图（思考状态）.png", "pet_think.webp"),
    ("pet/正侧面 90°（说话状态）.png", "pet_talk.webp"),
]

# Exact mapping matching engine.py PORTRAIT_VARIANTS for Chapter 1 characters
XIAOMAN_EMOTION_TO_FILE = {
    "挽袖": "p_xm_roll.webp",
    "疑惑": "p_xm_confused.webp",
    "专注": "p_xm_focused.webp",
    "松气": "p_xm_sigh.webp",
    "侧影": "p_xm_side.webp",
    "坚决": "p_xm_determined.webp",
    "独自": "p_xm_alone.webp",
    "思索": "p_xm_think.webp",
    "权衡": "p_xm_weigh.webp",
    "迟疑": "p_xm_hesitate.webp",
    "低头": "p_xm_headdown.webp",
    "一般": "p_xm_normal.webp",
    "苦笑": "p_xm_apology.webp",
    "满意": "p_xm_ponder.webp",
    "看食谱": "p_xm_dough.webp",
    "期待": "p_xm_serious.webp",
    "品尝": "p_xm_ponder.webp",
}

ZHANG_EMOTION_TO_FILE = {
    "进门": "p_zhang_enter.webp",
    "意外": "p_zhang_surprise.webp",
    "解释": "p_zhang_serious.webp",
    "请求": "p_zhang_ask.webp",
    "凝重": "p_zhang_serious.webp",
}

# Web presentation: these two roles have no dedicated art yet. Keep their
# dialogue off-screen, and give Xiaoman's alter ego her own existing face.
CHAPTER2_OFFSTAGE_SPEAKERS = {"迟迟", "迟迟妈妈"}
CHAPTER2_ENGINEER_PORTRAITS = {
    "标准": "林小满认真.png",
    "承认": "林小满若有所思.png",
    "坦白": "林小满意外.png",
    "_default": "林小满认真.png",
}


def resolve_portrait_src(portrait: str, emotion: str) -> str:
    if not portrait:
        return ""
    if portrait == "小满":
        fname = XIAOMAN_EMOTION_TO_FILE.get(emotion, "p_xm_normal.webp")
        return f"assets/{fname}"
    if portrait == "外婆":
        return "assets/p_grandma_phone.webp"
    if portrait == "张思铭":
        fname = ZHANG_EMOTION_TO_FILE.get(emotion, "p_zhang_enter.webp")
        return f"assets/{fname}"
    return ""


def convert_bg(src: Path, dst: Path) -> None:
    with Image.open(src) as im:
        rgb = im.convert("RGB")
        if rgb.width > 1280:
            ratio = 1280 / rgb.width
            rgb = rgb.resize((1280, round(rgb.height * ratio)), Image.Resampling.LANCZOS)
        rgb.save(dst, format="WEBP", quality=82, method=6)


def convert_rgba(src: Path, dst: Path, max_h: int) -> None:
    with Image.open(src) as im:
        rgba = im.convert("RGBA")
        if rgba.height > max_h:
            ratio = max_h / rgba.height
            rgba = rgba.resize((round(rgba.width * ratio), max_h), Image.Resampling.LANCZOS)
        rgba.save(dst, format="WEBP", quality=85, method=6)


def convert_pet(src: Path, dst: Path) -> None:
    with Image.open(src) as im:
        rgba = im.convert("RGBA")
        rgba.thumbnail((320, 320), Image.Resampling.LANCZOS)
        rgba.save(dst, format="WEBP", quality=88, method=6)


def transcode_media() -> None:
    bgm_src = ASSETS_IN / "bgm_theme.wav"
    bgm_dst = ASSETS_OUT / "bgm_theme.mp3"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(bgm_src), "-b:a", "96k", str(bgm_dst)],
        check=True,
    )

    vid_src = REPO_ROOT / "演示视频" / "3.mp4"
    vid_dst = ASSETS_OUT / "demo_highlight.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(vid_src),
            "-c:v", "libx264", "-preset", "medium", "-crf", "28",
            "-vf", "scale=1280:-2",
            "-c:a", "aac", "-b:a", "96k",
            "-movflags", "+faststart",
            str(vid_dst),
        ],
        check=True,
    )


def export_chapter1_json() -> None:
    sys.path.insert(0, str(GAME_DIR))
    import chapter1_content
    import story
    import shengzhou_food_kb
    from pet import pet_hints

    nodes = story.convert_story(chapter1_content.STORY)
    nodes["c012"] = {
        "type": "title_card",
        "chapter": "第一章",
        "title": "第一笼包子",
        "subtitle": "嵊笼乡 · 剡城寻味",
        "bg": "shop_interior",
        "brightness": 0.72,
        "next": "k001",
    }

    for node in nodes.values():
        bg_key = node.get("bg") or "shop_interior"
        if bg_key in BG_SPECS:
            node["bg_src"] = f"assets/{BG_SPECS[bg_key][1]}"
        else:
            node["bg_src"] = "assets/bg_shop_interior.webp"

        portrait = node.get("portrait", "")
        emotion = node.get("emotion", "")
        psrc = resolve_portrait_src(portrait, emotion)
        if psrc:
            node["portrait_src"] = psrc

    ch1_hints = {
        "s1_qa": "别有压力，嵊州古称「剡县」，当年有位大书法家晚年就隐居在金庭哦！答错也不会扣分。",
        "s2_qa": "想想看哪种民间说唱从嵊州乡间长出来，后来一路唱响全国大舞台？",
        "s3_qa": "外公最看重的那种「会呼吸的发酵面种」，靠时间慢慢养出来，不靠化学膨松剂。",
        "s4_qa": "相传一位孝子为了让牙口不好的母亲吃得爽滑，用早米榨出了细如银丝的小吃。",
        "s5_qa": "手艺就像外公留在厨房里的规矩，往往在师徒与家人朝夕相处里口传心授。",
        "s2_game__action": "调馅讲究顺序和方向！先把食材依次下盆，再顺着一个方向慢慢搅匀，肉馅才不散。",
        "s4_game__action": "22 个褶分两轮捏出，像给汤汁留好走的路，最后再轻轻收紧顶部就好。",
        "s5_game__action": "火候最考验耐心——等蒸汽指针稳稳游进金色区间再揭盖开笼！",
    }
    for k, v in pet_hints.HINTS.items():
        if k in nodes and isinstance(v, dict) and v.get("soft"):
            ch1_hints[k] = v["soft"]

    payload = {
        "start": "c001",
        "nodes": nodes,
        "kb": shengzhou_food_kb.KB,
        "fallbacks": shengzhou_food_kb.FALLBACK_REPLIES,
        "hints": ch1_hints,
    }
    out_file = DATA_OUT / "chapter1.json"
    out_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def export_chapter2_json() -> None:
    """Export the playable desktop chapter without regenerating Chapter 1's web edits."""
    sys.path.insert(0, str(GAME_DIR))
    from chapter2_content import STORY
    from engine import PORTRAIT_VARIANTS
    from engine import IngredientMatchMiniGame

    assets_dir = ASSETS_OUT / "chapter2"
    assets_dir.mkdir(parents=True, exist_ok=True)
    provenance = {}

    def asset(source: Path, kind: str) -> str:
        target = assets_dir / (source.stem + ".webp")
        if target.name not in provenance:
            if kind == "background":
                convert_bg(source, target)
            else:
                convert_rgba(source, target, max_h=540)
            provenance[target.name] = {"source": source.relative_to(REPO_ROOT).as_posix(), "conversion": "WebP; original game asset"}
            target.with_suffix(".webp.json").write_text(json.dumps({
                "prompt": "Original game asset from " + provenance[target.name]["source"] + "; converted to WebP for Chapter 2 web demo."
            }, ensure_ascii=False, indent=2), encoding="utf-8")
        return "assets/chapter2/" + target.name

    nodes = copy.deepcopy(STORY)
    nodes["chapter2_teaser"] = {
        "type": "card", "chapter": "第二章", "title": "会打招呼的包子",
        "subtitle": "标准之外还有温度", "bg": "ch2_title_card", "next": "z2_001",
    }
    nodes["chapter3_teaser"] = {
        "type": "ending", "chapter": 2, "bg": "ch2_title_card",
        "quote": "「对」是数据对了。「好」是吃的人笑了。",
    }
    for node in nodes.values():
        bg = node.get("bg", "shop_interior")
        if bg in BG_SPECS:
            node["bg_src"] = "assets/" + BG_SPECS[bg][1]
        else:
            source = ASSETS_IN / "backgrounds" / (bg + ".png")
            if not source.exists():
                raise FileNotFoundError(source)
            node["bg_src"] = asset(source, "background")
        if node.get("speaker") in CHAPTER2_OFFSTAGE_SPEAKERS:
            node["portrait"] = ""
            node["portrait_offstage"] = True
            node.pop("portrait_src", None)
        portrait = node.get("portrait", "")
        if portrait:
            variants = (CHAPTER2_ENGINEER_PORTRAITS if portrait == "工程师小满"
                        else PORTRAIT_VARIANTS.get(portrait, {}))
            filename = variants.get(node.get("emotion"), variants.get("_default", ""))
            if filename:
                source = ASSETS_IN / "portraits" / filename
                if not source.exists():
                    raise FileNotFoundError(source)
                node["portrait_src"] = asset(source, "portrait")
        if node["type"] == "card":
            node["type"] = "title_card"
            node["chapter"] = node.get("kicker", node.get("chapter", "第二章"))
    payload = {
        "start": "chapter2_teaser", "nodes": nodes,
        "ingredients": IngredientMatchMiniGame.INGREDIENTS,
        "ingredient_rounds": IngredientMatchMiniGame.STAGE_PAIRS,
        "hints": {
            "z2_2B_game": "每次翻开两张卡，记住食材的位置。相同的食材配成一对，七种食材都会入册。",
            "z2_2E_round1": "迟迟说的不是包子的大小。想想她的嘴唇先碰到了什么。",
            "z2_2E_round2": "那个小洞，让什么先跑出来跟迟迟打招呼？",
            "z2_2E_round3": "外公的分寸，可以从七味食材拼成的记忆或墙上的菜单里找到。",
            "z2_hide_game": "先压纸，再轻轻涂铅，最后揭纸。按次序完成，就能读到外公的字。",
        },
    }
    DATA_OUT.mkdir(parents=True, exist_ok=True)
    (DATA_OUT / "chapter2.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    (assets_dir / "provenance.json").write_text(json.dumps(provenance, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Exported Chapter 2: {len(nodes)} nodes, {len(provenance)} original game assets.")


def main() -> None:
    if "--chapter2" in sys.argv:
        export_chapter2_json()
        return
    ASSETS_OUT.mkdir(parents=True, exist_ok=True)
    DATA_OUT.mkdir(parents=True, exist_ok=True)

    for key, (rel_src, out_name) in BG_SPECS.items():
        src = ASSETS_IN / rel_src
        if not src.exists():
            raise FileNotFoundError(f"Missing bg asset: {src}")
        convert_bg(src, ASSETS_OUT / out_name)

    for rel_src, out_name in PORTRAIT_SPECS:
        src = ASSETS_IN / rel_src
        if not src.exists():
            raise FileNotFoundError(f"Missing portrait asset: {src}")
        convert_rgba(src, ASSETS_OUT / out_name, max_h=540)

    for rel_src, out_name in PET_SPECS:
        src = ASSETS_IN / rel_src
        if not src.exists():
            raise FileNotFoundError(f"Missing pet asset: {src}")
        convert_pet(src, ASSETS_OUT / out_name)

    transcode_media()
    export_chapter1_json()
    export_chapter2_json()

    total_bytes = sum(p.stat().st_size for p in ASSETS_OUT.rglob("*") if p.is_file())
    print(f"Built docs/assets ({total_bytes / (1024 * 1024):.2f} MB) and docs/data/chapter1.json successfully.")


if __name__ == "__main__":
    main()
