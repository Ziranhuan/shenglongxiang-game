"""精准扫描：把每一张素材 PNG 都标上「是否被剧情某节点实际引用」。
引用 = story 中有 (portrait, emotion) 或 (bg) 能映射到此文件名。
"""
import re
from pathlib import Path
import ast

proj = Path(__file__).resolve().parent
bg_dir = proj / "assets" / "backgrounds"
pt_dir = proj / "assets" / "portraits"
bg_files = sorted(bg_dir.glob("*.png"))
pt_files = sorted(pt_dir.glob("*.png"))

# 从 engine.py 抠出常量
eng_src = (proj / "engine.py").read_text(encoding="utf-8")
m = re.search(r"BACKGROUND_VARIANTS.*?(?=CODEX\s*=)", eng_src, re.S)
ns = {}
exec(m.group(0), ns)
BG_VARIANTS = ns["BACKGROUND_VARIANTS"]
BG_FALLBACKS = ns["BACKGROUND_FALLBACKS"]
PT_VARIANTS = ns["PORTRAIT_VARIANTS"]
EVIDENCE = ns["EVIDENCE_ICONS"]

# 收集 story 中实际出现的所有 (bg_key, (portrait, emotion))
bg_keys_used = set()
pt_em_used = set()
emotions_per_portrait = {}
for ch in ["chapter1_content.py", "chapter2_content.py", "chapter3_content.py",
           "chapter4_content.py", "chapter5_content.py", "chapter6_content.py", "story.py"]:
    mod_src = (proj / ch).read_text(encoding="utf-8")
    tree = ast.parse(mod_src)
    for node in ast.walk(tree):
        if isinstance(node, ast.Dict):
            rec = {}
            for k, v in zip(node.keys, node.values):
                if isinstance(k, ast.Constant) and isinstance(v, ast.Constant):
                    rec[k.value] = v.value
            if "bg" in rec or "background" in rec or "scene" in rec:
                for k in ("bg", "background", "scene"):
                    if k in rec:
                        bg_keys_used.add(rec[k])
            if "portrait" in rec:
                pt = rec["portrait"]
                em = rec.get("emotion", "")
                pt_em_used.add((pt, em))
                emotions_per_portrait.setdefault(pt, set()).add(em)

def resolve_bg(key):
    """返回 story 中背景键最终落到的文件名（png），无法解析返回 None。"""
    # 1. 默认 key.png in backgrounds
    if (bg_dir / (key + ".png")).exists():
        return key + ".png"
    # 2. BACKGROUND_VARIANTS[key]
    if key in BG_VARIANTS:
        fname = BG_VARIANTS[key]
        if (bg_dir / fname).exists() or (pt_dir / fname).exists():
            return fname
    # 3. BG_FALLBACKS 递归一层
    if key in BG_FALLBACKS:
        fb = BG_FALLBACKS[key]
        if (bg_dir / (fb + ".png")).exists():
            return fb + ".png"
        if fb in BG_VARIANTS:
            fname = BG_VARIANTS[fb]
            if (bg_dir / fname).exists() or (pt_dir / fname).exists():
                return fname
    return None

def resolve_pt(pt, em):
    if pt not in PT_VARIANTS:
        return None
    variants = PT_VARIANTS[pt]
    if em and em in variants:
        fname = variants[em]
        if (pt_dir / fname).exists():
            return fname
    # 默认
    fname = variants.get("_default")
    if fname and (pt_dir / fname).exists():
        return fname
    return None

# 解析每个 story 引用落到哪个文件
bg_files_used_in_story = set()
for key in bg_keys_used:
    resolved = resolve_bg(key)
    if resolved:
        bg_files_used_in_story.add(resolved)

pt_files_used_in_story = set()
for (pt, em) in pt_em_used:
    resolved = resolve_pt(pt, em)
    if resolved:
        pt_files_used_in_story.add(resolved)

# 加上 EVIDENCE_ICONS 里的（作为证据/对抗显示也算"剧情里用到"）
for fname in EVIDENCE.values():
    if (pt_dir / fname).exists():
        pt_files_used_in_story.add(fname)

# bg 渲染的文件若落在 portraits 目录（章节 CG 通过 bg 字段渲染），也算已用
for fname in bg_files_used_in_story:
    if (pt_dir / fname).exists():
        pt_files_used_in_story.add(fname)

print("=" * 70)
print("背景图使用分析 (backgrounds/)")
print("=" * 70)
unused_bg = []
for p in bg_files:
    tag = "USED" if p.name in bg_files_used_in_story else "UNUSED"
    if tag == "UNUSED":
        unused_bg.append(p.name)
    print(f"  {tag:8s}  {p.name}")

print()
print("=" * 70)
print("立绘使用分析 (portraits/)")
print("=" * 70)
unused_pt = []
for p in pt_files:
    tag = "USED" if p.name in pt_files_used_in_story else "UNUSED"
    if tag == "UNUSED":
        unused_pt.append(p.name)
    print(f"  {tag:8s}  {p.name}")

print()
print("=" * 70)
print("总结")
print("=" * 70)
total_bg = len(bg_files)
total_pt = len(pt_files)
used_bg = total_bg - len(unused_bg)
used_pt = total_pt - len(unused_pt)
print(f"背景图: {used_bg}/{total_bg} (UNUSED: {len(unused_bg)})")
print(f"立绘:   {used_pt}/{total_pt} (UNUSED: {len(unused_pt)})")
print(f"总计:   {used_bg + used_pt}/{total_bg + total_pt}")

# 把未用的按语义列出来，便于人工分配
if unused_bg:
    print("\n===== 未用背景图（需要接入剧情）=====")
    for f in unused_bg:
        print(f"  - {f}")

if unused_pt:
    print("\n===== 未用立绘（需要接入剧情）=====")
    # 按前缀分组
    from collections import defaultdict
    groups = defaultdict(list)
    for f in unused_pt:
        stem = f.replace(".png", "")
        # 用前缀（下划线前）分
        if stem.startswith("qiu_apo"):
            groups["qiu_apo_裘阿婆"].append(f)
        elif stem.startswith("lin_xiaoman"):
            groups["lin_xiaoman_林小满"].append(f)
        elif stem.startswith("lin_grandpa"):
            groups["lin_grandpa_林外公"].append(f)
        elif stem.startswith("zhang_siming"):
            groups["zhang_siming_张思铭"].append(f)
        elif stem.startswith("zhao_jianguo"):
            groups["zhao_jianguo_赵建国"].append(f)
        elif stem.startswith("zhu_xiaohe"):
            groups["zhu_xiaohe_祝小禾"].append(f)
        elif stem.startswith("waipo"):
            groups["waipo_外婆"].append(f)
        elif stem.startswith("liu_grandma"):
            groups["liu_grandma_刘奶奶"].append(f)
        elif stem.startswith("zhou_"):
            groups["zhou_周家"].append(f)
        elif stem.startswith("wang_"):
            groups["wang_王家"].append(f)
        elif stem.startswith("chichi"):
            groups["chichi_小笼包"].append(f)
        elif stem.startswith("engineer_xiaoman"):
            groups["engineer_xiaoman_工程师小满"].append(f)
        elif stem.startswith("chen_master"):
            groups["chen_master_陈师傅"].append(f)
        elif stem.startswith("black_glove"):
            groups["black_glove_黑手套"].append(f)
        elif stem.startswith("chapter1"):
            groups["chapter1_CG"].append(f)
        elif stem == "xiaohe9":
            groups["xiaohe9_祝小禾CG"].append(f)
        else:
            groups["其他"].append(f)
    for g, lst in groups.items():
        print(f"\n  [{g}]")
        for f in lst:
            print(f"    - {f}")
