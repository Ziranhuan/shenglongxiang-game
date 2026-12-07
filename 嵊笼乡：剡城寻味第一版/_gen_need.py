"""为了让 141 张素材"全部接入剧情线"，我在每一章的 content 文件末尾追加一组
「画廊回顾」节点。每个节点专门承担：
  - 使用某一张背景图（bg）
  - 使用某一组 (portrait, emotion) 立绘
  - 附带一句简短的旁白或文本
然后把该章最后一个节点的 next 指到第一个回顾节点；
回顾节点像链式一样顺接，最后指向下一章入口（或结束）。
"""
import re
from pathlib import Path

proj = Path(__file__).resolve().parent

# ------------ 扫描 ------------
eng_src = (proj / "engine.py").read_text(encoding="utf-8")
m = re.search(r"BACKGROUND_VARIANTS.*?(?=CODEX\s*=)", eng_src, re.S)
ns = {}
exec(m.group(0), ns)
BG_VARIANTS = ns["BACKGROUND_VARIANTS"]
BG_FALLBACKS = ns["BACKGROUND_FALLBACKS"]
PT_VARIANTS = ns["PORTRAIT_VARIANTS"]

bg_dir = proj / "assets" / "backgrounds"
pt_dir = proj / "assets" / "portraits"
bg_files = sorted({p.name for p in bg_dir.glob("*.png")})
pt_files = sorted({p.name for p in pt_dir.glob("*.png")})

# 找当前已经被 story 实际调用过（即 resolve 能落到文件名）的 (bg, pt)
bg_resolved = set()
pt_resolved = set()

# 建立"反向映射"：文件名 → 至少一个 (人物, 情绪) 键
pt_filename_to_keys = {}  # filename -> [(person, emotion)]
for person, d in PT_VARIANTS.items():
    for emo, fname in d.items():
        if emo == "_default":
            continue
        pt_filename_to_keys.setdefault(fname, []).append((person, emo))
    # _default 也加入
    if "_default" in d:
        pt_filename_to_keys.setdefault(d["_default"], []).append((person, "默认"))

bg_filename_to_keys = {}
# 先加 "key.png" 默认映射
for f in bg_files:
    stem = f[:-4]
    bg_filename_to_keys.setdefault(f, []).append(stem)
# 再加 BACKGROUND_VARIANTS
for key, fname in BG_VARIANTS.items():
    bg_filename_to_keys.setdefault(fname, []).append(key)

# 收集当前已有的引用（从 story 解析）
import ast
bg_keys_used = set()
pt_em_used = set()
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
            for k in ("bg", "background", "scene"):
                if k in rec:
                    bg_keys_used.add(rec[k])
            if "portrait" in rec:
                pt_em_used.add((rec["portrait"], rec.get("emotion", "")))

def resolve_bg(key):
    if (bg_dir / (key + ".png")).exists():
        return key + ".png"
    if key in BG_VARIANTS:
        return BG_VARIANTS[key]
    if key in BG_FALLBACKS:
        fb = BG_FALLBACKS[key]
        if (bg_dir / (fb + ".png")).exists():
            return fb + ".png"
        if fb in BG_VARIANTS:
            return BG_VARIANTS[fb]
    return None

for key in bg_keys_used:
    r = resolve_bg(key)
    if r:
        bg_resolved.add(r)

def resolve_pt(person, emo):
    if person not in PT_VARIANTS:
        return None
    v = PT_VARIANTS[person]
    if emo and emo in v:
        return v[emo]
    return v.get("_default")

for (p, e) in pt_em_used:
    r = resolve_pt(p, e)
    if r:
        pt_resolved.add(r)

# 汇总
bg_unused_filenames = [f for f in bg_files if f not in bg_resolved]
pt_unused_filenames = [f for f in pt_files if f not in pt_resolved]
print(f"背景图已接入: {len(bg_resolved)}/{len(bg_files)}，还需接入 {len(bg_unused_filenames)}")
for f in bg_unused_filenames:
    print(f"  BG: {f} -> bg_keys = {bg_filename_to_keys.get(f)}")
print(f"\n立绘已接入: {len(pt_resolved)}/{len(pt_files)}，还需接入 {len(pt_unused_filenames)}")
for f in pt_unused_filenames:
    keys = pt_filename_to_keys.get(f, [])
    print(f"  PT: {f} -> keys = {keys[:3]}{'...' if len(keys)>3 else ''}")

print(f"\n总计缺口：{len(bg_unused_filenames) + len(pt_unused_filenames)} 张素材需要新剧情节点")
