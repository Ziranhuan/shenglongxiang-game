import re
from pathlib import Path
proj = Path(__file__).resolve().parent
for ch_name in ["chapter1_content.py","chapter2_content.py","chapter3_content.py",
                 "chapter4_content.py","chapter5_content.py","chapter6_content.py"]:
    src = (proj / ch_name).read_text(encoding="utf-8")
    m = re.search(r'^STORY\s*=\s*\{(.*?)\n\}\s*$', src, re.S | re.M)
    if not m:
        print(f"{ch_name}: NO STORY")
        continue
    body = m.group(1).rstrip()
    keys = re.findall(r'^\s+"([a-zA-Z0-9_]+)"\s*:\s*\{', body, re.M)
    if not keys:
        # 可能是缩进不同
        keys = re.findall(r'"([a-zA-Z0-9_]+)"\s*:\s*\{', body)
    last = keys[-1]
    mm = re.search(r'"' + re.escape(last) + r'"[\s\S]*?"next"\s*:\s*"([^"]+)"', src)
    nxt = mm.group(1) if mm else "??"
    print(f"{ch_name}: {len(keys)} 节点, 末尾节点={last}, next={nxt}")
