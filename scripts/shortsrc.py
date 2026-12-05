"""کوتاه‌ویدئوها برشِ سخنرانی‌های پیشین‌اند؛ تاریخِ انتشارشان تاریخِ سخن نیست.
python3 scripts/shortsrc.py → youtube/source.json: {کوتاه: {src, date, hit}} ؛ src فقط اگر گفتار واقعاً در آن سخنرانی پیدا شود (hit = سهمِ پنج‌واژه‌ای‌های مشترک)."""
import json, re
from pathlib import Path
Y = Path(__file__).resolve().parent.parent / 'youtube'
def grams(i, n=5):
    w = re.findall(r"[a-z']+", re.sub(r'\[[^\]]*\]|^#.*', ' ', (Y / f'transcripts/{i}.txt').read_text(), flags=re.M).lower())
    return {tuple(w[k:k + n]) for k in range(len(w) - n + 1)}
def main():
    V = [json.loads(l) for l in open(Y / 'videos.jsonl')]
    V = [v for v in V if (Y / f"transcripts/{v['id']}.txt").exists()]
    num = {int(m[1]): v for v in V if v['duration'] > 600 and (m := re.match(r'YT\s?(\d+)', v['title'] or ''))}
    G, out, bad = {}, {}, []
    for v in V:
        if v['duration'] > 600 or re.match(r'(YT|MS)\s?\d', v['title'] or ''): continue
        t = v['description'] or ''; s = grams(v['id']); best = (0, '')
        for n in dict.fromkeys(int(x) for x in re.findall(r'YT\s?-?(\d+)', t)):
            if n in num and num[n]['date'] <= v['date']:
                k = num[n]['id']; G[k] = G.get(k) or grams(k); best = max(best, (len(s & G[k]) / max(len(s), 1), k))
        if best[0] >= .15: out[v['id']] = {'src': best[1], 'date': next(x['date'] for x in V if x['id'] == best[1]), 'hit': round(best[0], 2)}
        elif m := re.search(r'MQ ?Live (\d{4})-(\d\d)-(\d\d)', t): out[v['id']] = {'src': 'MQLive', 'date': ''.join(m.groups()), 'hit': None}
        else: bad.append((v['id'], v['date'], round(best[0], 2), best[1], v['title'][:50]))
    (Y / 'source.json').write_text(json.dumps(out, ensure_ascii=False, indent=0, sort_keys=True) + '\n')
    print(len(out), 'کوتاه با منبع؛', len(bad), 'بی‌منبع'); print(*bad, sep='\n')
    h = sorted(x['hit'] for x in out.values() if x['hit']); print('کمترین hit', h[:8], 'میانه', h[len(h) // 2])
if __name__ == '__main__': main()
