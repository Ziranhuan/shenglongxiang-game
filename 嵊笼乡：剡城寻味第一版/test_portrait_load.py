"""Test portrait loading - simulate what engine does."""
from pathlib import Path
from PIL import Image, ImageTk

base = Path('.')
portraits_dir = base / 'assets' / 'portraits'

# Simulate preload_portraits
portrait_cache = {}
if portraits_dir.is_dir():
    for path in portraits_dir.glob("*.png"):
        try:
            with Image.open(str(path)) as source:
                portrait_cache[path.name] = source.convert("RGBA")
        except Exception as e:
            print(f"ERROR loading {path.name}: {e}")

print(f"Portrait cache size: {len(portrait_cache)}")

# Test specific files from PORTRAIT_VARIANTS
test_files = [
    "学生剪影.png",      # 张思铭 default
    "微笑剪影.png",      # 外婆 default
    "lin_xiaoman_confused.png",  # 小满 疑惑
    "lin_xiaoman_side.png",      # 小满 侧影
    "林小满一愣.png",            # 小满 一愣
    "qiu_apo_pingjing.png",      # 裘阿婆 平静
    "王伯（茶馆老板）平静.png",  # 王伯 default
    "陈班主正常.png",            # 陈班主 default
    "修伞老金冷淡防备.png",      # 老金 default
]

for fname in test_files:
    if fname in portrait_cache:
        img = portrait_cache[fname]
        print(f"  {fname}: OK, size={img.size}, mode={img.mode}")
        # Try creating a PhotoImage
        try:
            photo = ImageTk.PhotoImage(img.resize((100, 100), Image.LANCZOS))
            print(f"    PhotoImage created successfully")
        except Exception as e:
            print(f"    PhotoImage ERROR: {e}")
    else:
        print(f"  {fname}: MISSING from cache!")

# Check PORTRAIT_VARIANTS mapping for key characters
print("\n=== Checking all PORTRAIT_VARIANTS files ===")
# Import PORTRAIT_VARIANTS from engine
import ast, sys
sys.path.insert(0, '.')

# Parse engine.py to get PORTRAIT_VARIANTS
with open('engine.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find all image filenames referenced in PORTRAIT_VARIANTS
tree = ast.parse(content)
variants = {}
for node in ast.walk(tree):
    if isinstance(node, ast.AnnAssign):
        if isinstance(node.target, ast.Name) and node.target.id == 'PORTRAIT_VARIANTS':
            if isinstance(node.value, ast.Dict):
                for k, v in zip(node.value.keys, node.value.values):
                    if isinstance(k, ast.Constant) and isinstance(v, ast.Dict):
                        char_name = k.value
                        variants[char_name] = []
                        for ek, ev in zip(v.keys, v.values):
                            if isinstance(ek, ast.Constant) and isinstance(ev, ast.Constant):
                                fname = ev.value
                                variants[char_name].append(fname)
                                if fname not in portrait_cache:
                                    print(f"MISSING: {char_name} -> {fname}")

print(f"\nTotal characters in PORTRAIT_VARIANTS: {len(variants)}")
print(f"All files accounted for above")
