"""调试：为什么 gallery 节点里的 portrait 没 resolve 到文件。"""
import sys
from pathlib import Path
proj = Path(__file__).resolve().parent
sys.path.insert(0, str(proj))

from story import convert_story, ASSETS_DIR, PORTRAITS_DIR
from engine import PORTRAIT_VARIANTS, BACKGROUND_VARIANTS, BACKGROUND_FALLBACKS

story = convert_story()

# 取第一个 gallery_* 节点的 portrait/emotion
gals = [(nid, story[nid]) for nid in sorted(story) if nid.startswith("gallery_") or nid in ("gallery_entry","gallery_close")]
print(f"gallery 节点数: {len(gals)}")

# 看看 PORTRAIT_VARIANTS 中"素材赏"是否进来了
print('"素材赏" in PORTRAIT_VARIANTS:', "素材赏" in PORTRAIT_VARIANTS)
if "素材赏" in PORTRAIT_VARIANTS:
    print(f"素材赏 keys: {list(PORTRAIT_VARIANTS['素材赏'].keys())[:5]} ... 共 {len(PORTRAIT_VARIANTS['素材赏'])}")

# 以 "黑手套" + "剪影" 直接查
print()
print("测试 resolve('黑手套', '剪影') → filename?")
v = PORTRAIT_VARIANTS.get("黑手套", {})
print(f"  黑手套 variants keys: {list(v.keys())}")
print(f"  剪影 → {v.get('剪影')}")

# 直接看 gallery_000 的 portrait/emotion
nid, node = gals[0]
print(f"\ngallery_000 bg={node.get('bg')}, portrait={node.get('portrait')}, emo={node.get('emotion')}")

# 再看"老金-冷淡防备"是否有
v2 = PORTRAIT_VARIANTS.get("老金", {})
print(f"\n老金 variants 中的 '冷淡防备' → {v2.get('冷淡防备')}")

# 查 resolve 逻辑
def resolve_pt(person, emo):
    v = PORTRAIT_VARIANTS.get(person)
    if not v:
        return None
    if emo and emo in v:
        return v[emo]
    return v.get("_default")

# 用第一个 gallery 节点
for nid, node in gals[:10]:
    p = node.get("portrait")
    e = node.get("emotion")
    if p:
        r = resolve_pt(p, e)
        print(f"{nid}: {p}/{e} → {r}")
