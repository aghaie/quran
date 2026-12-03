"""ویدئوهای اصلی (بدون MS که بازگوییِ سوم‌شخص است، بدون holdout، بدون نسخهٔ کوتاه تکراری) به ترتیب تاریخ → method/vchunks/NN.txt"""
import json, re
from pathlib import Path
HOLD = {'YT70', 'YT143', 'YT162', 'YT182', 'YT189'}
rows = [json.loads(l) for l in open('youtube/videos.jsonl')]
rows = [r for r in rows if r.get('status') == 'ok']
rows.sort(key=lambda r: (r.get('date') or '', r['id']))
code = lambda r: (re.match(r'\s*(YT\s?\d+|MS\d+)', r.get('title') or '') or [''])[0].replace(' ', '')
keep = [r for r in rows if not code(r).startswith('MS') and code(r) not in HOLD and 'Shorter Version' not in (r.get('title') or '')]
Path('method/holdout.json').write_text(json.dumps([{'id': r['id'], 'title': r['title']} for r in rows if code(r) in HOLD], ensure_ascii=False, indent=1))
chunks, cur, n = [], [], 0
for r in keep:
    t = Path(f"youtube/transcripts/{r['id']}.txt").read_text()
    w = len(t.split())
    if cur and n + w > 60_000:
        chunks.append(cur); cur, n = [], 0
    cur.append((r, t)); n += w
chunks.append(cur)
for i, c in enumerate(chunks, 1):
    Path(f'method/vchunks/{i:02}.txt').write_text(''.join(f"\n===== VIDEO {r['id']} | {r.get('date')} | {r['tab']} =====\n{t}" for r, t in c))
    print(i, len(c), c[0][1].split('\n')[0][:40], '…', sum(len(t.split()) for _, t in c))
print('videos', len(keep), 'holdout', len(json.load(open('method/holdout.json'))))
