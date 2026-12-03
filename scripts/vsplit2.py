"""ویدئوهای whisper که هنوز استخراج نشده‌اند → method/vchunks/NN.txt (شماره‌ها از آخرین ادامه می‌یابد). اجرا: python3 vsplit2.py"""
import glob, json, re
from pathlib import Path
done = set()
for f in glob.glob('method/ventries/*.jsonl'):
    done |= {json.loads(l)['id'] for l in open(f) if l.strip()}
rows = [json.loads(l) for l in open('youtube/videos.jsonl')]
new = sorted([r for r in rows if r.get('lang') == 'whisper' and r['id'] not in done], key=lambda r: (r.get('date') or '', r['id']))
n = max(int(Path(p).stem) for p in glob.glob('method/vchunks/*.txt'))
cur, w = [], 0
def flush():
    global cur, w, n
    if not cur: return
    n += 1
    Path(f'method/vchunks/{n:02}.txt').write_text(''.join(f"\n===== VIDEO {r['id']} | {r.get('date')} | {r['tab']} =====\n{t}" for r, t in cur))
    print(f'{n:02}', [r['id'] for r, _ in cur], w); cur, w = [], 0
for r in new:
    t = Path(f"youtube/transcripts/{r['id']}.txt").read_text(); k = len(t.split())
    if cur and w + k > 60_000: flush()
    cur.append((r, t)); w += k
flush()
print('new videos', len(new))
