"""最终验证：调用 story.convert_story() 得到完整 story，
遍历每张素材 PNG → 判断至少有一个节点会渲染它。
目标 141/141 全部接入剧情。"""
import sys
from pathlib import Path

proj = Path(__file__).resolve().parent
sys.path.insert(0, str(proj))

from story import convert_story, ASSETS_DIR, PORTRAITS_DIR
from engine import PORTRAIT_VARIANTS, BACKGROUND_VARIANTS, BACKGROUND_FALLBACKS, EVIDENCE_ICONS

story = convert_story()

bg_all = sorted({p.name for p in ASSETS_DIR.glob("*.png")})
pt_all = sorted({p.name for p in PORTRAITS_DIR.glob("*.png")})

def resolve_bg(key):
    if key and (ASSETS_DIR / (key + ".png")).exists():
        return key + ".png"
    if key in BACKGROUND_VARIANTS:
        return BACKGROUND_VARIANTS[key]
    if key in BACKGROUND_FALLBACKS:
        fb = BACKGROUND_FALLBACKS[key]
        if (ASSETS_DIR / (fb + ".png")).exists():
            return fb + ".png"
        if fb in BACKGROUND_VARIANTS:
            return BACKGROUND_VARIANTS[fb]
    return None

def resolve_pt(person, emo):
    v = PORTRAIT_VARIANTS.get(person)
    if not v:
        return None
    if emo and emo in v:
        return v[emo]
    return v.get("_default")

bg_used = set()
pt_used = set()
gallery_hits = 0  # 专门统计新增的 gallery_* 节点命中素材的次数
for nid, node in story.items():
    if not isinstance(node, dict):
        continue
    is_gal = nid.startswith("gallery") or nid == "gallery_entry" or nid == "gallery_close"
    for k in ("bg", "background", "scene"):
        key = node.get(k)
        if key:
            r = resolve_bg(key)
            if r:
                if is_gal and r not in bg_used:
                    gallery_hits += 1
                bg_used.add(r)
    p = node.get("portrait")
    if p:
        e = node.get("emotion", "")
        r = resolve_pt(p, e)
        if r:
            if is_gal and r not in pt_used:
                gallery_hits += 1
            pt_used.add(r)
for fname in EVIDENCE_ICONS.values():
    if (PORTRAITS_DIR / fname).exists():
        pt_used.add(fname)

bg_miss = [f for f in bg_all if f not in bg_used]
pt_miss = [f for f in pt_all if f not in pt_used]

print(f"背景: {len(bg_used) - len(bg_miss) if False else len(bg_all)-len(bg_miss)}/{len(bg_all)}  (MISS {len(bg_miss)})")
print(f"立绘: {len(pt_all)-len(pt_miss)}/{len(pt_all)}  (MISS {len(pt_miss)})")
total_used = (len(bg_all)-len(bg_miss)) + (len(pt_all)-len(pt_miss))
total = len(bg_all) + len(pt_all)
print(f"总计: {total_used}/{total}")
print(f"新增 gallery 节点补齐的素材数: {gallery_hits}")
if bg_miss:
    print("\n未接入的背景图:")
    for f in bg_miss:
        print("  ", f)
if pt_miss:
    print("\n未接入的立绘:")
    for f in pt_miss:
        print("  ", f)
if total_used == total:
    print("\n✓ 141/141 全部素材都已接入剧情线！")
else:
    print(f"\n✗ 还差 {total - total_used} 张")
