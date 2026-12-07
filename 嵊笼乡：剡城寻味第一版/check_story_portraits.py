"""Find ALL portrait/emotion pairs in story files and check against PORTRAIT_VARIANTS."""
import ast
from pathlib import Path

CHAPTER_FILES = [
    'chapter1_content.py', 'chapter2_content.py', 'chapter3_content.py',
    'chapter4_content.py', 'chapter5_content.py', 'chapter6_content.py',
]

# Get PORTRAIT_VARIANTS
with open('engine.py', 'r', encoding='utf-8') as fh:
    content = fh.read()
tree = ast.parse(content)
variants = {}
for node in ast.walk(tree):
    if isinstance(node, ast.AnnAssign):
        if isinstance(node.target, ast.Name) and node.target.id == 'PORTRAIT_VARIANTS':
            if isinstance(node.value, ast.Dict):
                for k, v in zip(node.value.keys, node.value.values):
                    if isinstance(k, ast.Constant) and isinstance(v, ast.Dict):
                        char_name = k.value
                        variants[char_name] = set()
                        for ek in v.keys:
                            if isinstance(ek, ast.Constant):
                                variants[char_name].add(ek.value)

print(f'PORTRAIT_VARIANTS has {len(variants)} characters')

# Collect all unique portrait names used in stories
used_portraits = set()
for f in CHAPTER_FILES:
    p = Path(f)
    if not p.exists():
        continue
    with open(p, 'r', encoding='utf-8') as fh:
        content = fh.read()
    try:
        tree = ast.parse(content)
    except Exception:
        continue
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == 'STORY':
                    if isinstance(node.value, ast.Dict):
                        for key, val in zip(node.value.keys, node.value.values):
                            if isinstance(val, ast.Dict):
                                portrait = None
                                emotion = None
                                for k, v in zip(val.keys, val.values):
                                    if isinstance(k, ast.Constant):
                                        if k.value == 'portrait' and isinstance(v, ast.Constant):
                                            portrait = v.value
                                        if k.value == 'emotion' and isinstance(v, ast.Constant):
                                            emotion = v.value
                                if portrait:
                                    used_portraits.add((portrait, emotion or ''))

# Find portraits NOT in PORTRAIT_VARIANTS
missing_chars = set()
for portrait, emotion in sorted(used_portraits):
    if portrait not in variants:
        missing_chars.add(portrait)
        print(f'MISSING character: "{portrait}" (emotion="{emotion}")')

print(f'\nCharacters used in stories but NOT in PORTRAIT_VARIANTS: {len(missing_chars)}')

# Check which emotions are missing for existing characters
print('\n=== Checking emotion coverage ===')
for portrait, emotion in sorted(used_portraits):
    if portrait in variants:
        if emotion and emotion not in variants[portrait] and emotion != '_default':
            print(f'  {portrait}/{emotion} -> emotion not in variants, will fallback to _default')

# List all unique character names used
all_chars = set(p for p, e in used_portraits)
print(f'\nAll characters used in stories: {len(all_chars)}')
for c in sorted(all_chars):
    if c in variants:
        print(f'  {c}: OK ({len(variants[c])} emotions mapped)')
    else:
        print(f'  {c}: MISSING from PORTRAIT_VARIANTS')
