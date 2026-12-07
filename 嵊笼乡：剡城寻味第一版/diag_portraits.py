"""Diagnose why portraits don't show."""
from pathlib import Path
from PIL import Image
import sys

base = Path('.')
portraits_dir = base / 'assets' / 'portraits'

# Check some specific files
files_to_check = [
    '学生剪影.png', '微笑剪影.png', '失落剪影.png',
    '林小满一愣.png', '林小满正常.png', '外婆.png',
]

for fname in files_to_check:
    path = portraits_dir / fname
    if path.exists():
        with Image.open(str(path)) as img:
            print(f'{fname}: {img.size} mode={img.mode}')
    else:
        print(f'{fname}: MISSING!')

# List all PNGs
all_pngs = sorted(portraits_dir.glob('*.png'))
print(f'\nTotal portrait PNGs: {len(all_pngs)}')

# Check files that start with specific names
for prefix in ['林小满', '外婆', '张思铭', '陈班主', '王伯', '祝小禾', '老金', '陈伯', '裘阿婆']:
    matching = [f.name for f in all_pngs if f.name.startswith(prefix)]
    if matching:
        print(f'\n{prefix}: {len(matching)} files')
        for m in matching[:5]:
            print(f'  {m}')
    else:
        print(f'\n{prefix}: NO files found!')
