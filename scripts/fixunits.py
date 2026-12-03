"""whisper متن‌ها (raw/) → واحدهای کار ≤۶۰۰۰ واژه: method/fix/units.txt (id start end)"""
import json
from pathlib import Path
R = Path('youtube/transcripts/raw'); out = []
for p in sorted(R.glob('*.txt')):
    L = p.read_text().split('\n'); s, w = 1, 0
    for i, l in enumerate(L, 1):
        w += len(l.split())
        if w >= 6000: out.append((p.stem, s, i)); s, w = i + 1, 0
    if s <= len(L) and w: out.append((p.stem, s, len(L)))
Path('method/fix/units.txt').write_text('\n'.join(' '.join(map(str, u)) for u in out) + '\n'); print(len(out))
