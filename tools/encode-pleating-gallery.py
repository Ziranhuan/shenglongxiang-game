"""Encode the real screenshots produced by record-pleating-gallery.cjs."""
import hashlib
import json
from pathlib import Path

from PIL import Image

root = Path(__file__).resolve().parent.parent
capture = root / '.capture-pleating-gallery'
gallery = root / 'docs/assets/gallery'
metadata = json.loads((capture / 'capture.json').read_text(encoding='utf-8'))
source = root / '收褶试玩-视觉重做.html'
source_hash = hashlib.sha256(source.read_bytes()).hexdigest()
poster = Image.open(capture / 'pleating-poster.png').convert('RGB')
entries = []


def provenance(file, size):
    return {
        'file': file,
        'source': source.name,
        'sourceSha256': source_hash,
        'method': 'Actual pointer gameplay in Chromium: filling, clockwise folding with lift and resume, all 22 pleats, centered seal and excellent completion.',
        'transform': 'Game element capture, proportional resize and WebP encoding; no retouching or compositing.',
        'size': list(size),
        'bytes': (gallery / file).stat().st_size,
        'origin': 'tools/record-pleating-gallery.cjs and tools/encode-pleating-gallery.py',
    }


for label, width in [('640', 640), ('960', 960), ('full', poster.width)]:
    size = (width, round(width * poster.height / poster.width))
    file = f'pleating-{label}.webp'
    poster.resize(size, Image.Resampling.LANCZOS).save(gallery / file, quality=86, method=6)
    entries.append(provenance(file, size))

frames = []
durations = []
size = (640, round(640 * poster.height / poster.width))
for i, frame in enumerate(metadata['frames']):
    with Image.open(capture / frame['file']) as image:
        frames.append(image.convert('RGB').resize(size, Image.Resampling.LANCZOS))
    next_at = metadata['frames'][i + 1]['at'] if i + 1 < len(metadata['frames']) else frame['at'] + .2
    durations.append(max(20, round((next_at - frame['at']) * 1000)))
file = 'pleating-motion-640.webp'
frames[0].save(gallery / file, save_all=True, append_images=frames[1:], duration=durations, loop=0, quality=78, method=6, minimize_size=True)
entry = provenance(file, size)
with Image.open(gallery / file) as encoded:
    encoded_frames = encoded.n_frames
entry.update(frames=encoded_frames, capturedFrames=len(frames), durationMs=sum(durations), accessibility='Static poster for reduced motion, offscreen content and hidden tabs.')
entries.append(entry)

catalog_path = gallery / 'provenance.json'
catalog = json.loads(catalog_path.read_text(encoding='utf-8'))
catalog = [row for row in catalog if not row['file'].startswith('pleating-')]
insert_at = next(i for i, row in enumerate(catalog) if row['file'].startswith('tasting-'))
catalog[insert_at:insert_at] = entries
catalog_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(entries, ensure_ascii=False, indent=2))
