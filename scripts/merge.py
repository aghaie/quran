"""متن گفتار (youtube/transcripts) + متن اسلاید (youtube/slides) → youtube/merged/<id>.txt، به ترتیب زمان.
هر بند ۳۰ ثانیه‌ای: سطر گفتار، سپس «⟦اسلاید⟧» با آیه‌های سنجیده با مصحف (method/fix/quran.txt) و متن‌های انگلیسی اسلاید.
آیه: اگر اسلاید شمارهٔ آیه دارد ({12:28}) همان آیه؛ وگرنه نزدیک‌ترین آیه به خط عربی (همپوشانی واژه ≥ ۰٫۶).
اجرا: python3 merge.py [ID…]  (بی‌آرگومان: همهٔ ویدئوهایی که خروجی اسلاید دارند)
"""
import collections, re, sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
Q = {}
for l in (R / 'method/fix/quran.txt').read_text(encoding='utf-8').splitlines():
    s, a, t = l.split('|', 2); Q[(int(s), int(a))] = t
TASHKEEL = re.compile(r'[ؐ-ًؚ-ٰٟۖ-ۭـ]')
norm = lambda s: re.sub(r'\s+', ' ', re.sub(r'[ىي]', 'ي', re.sub(r'[أإآٱ]', 'ا', TASHKEEL.sub('', s)))).strip()
IDX = collections.defaultdict(set); NW = {}
for k, t in Q.items():
    ws = norm(t).split(); NW[k] = set(ws)
    for w in set(ws):
        if len(w) > 2: IDX[w].add(k)
digs = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')


def verse_for(line):
    ws = [w for w in norm(re.sub(r'[{(\[]?\d+:\d+[})\]]?', ' ', line.translate(digs))).split() if len(w) > 2]
    if len(ws) < 3: return None
    c = collections.Counter(k for w in set(ws) for k in IDX.get(w, ()))
    if not c: return None
    k, n = c.most_common(1)[0]
    return k if n / len(set(ws)) >= 0.6 and n >= 3 else None


def merge(vid):
    sp = (R / f'youtube/transcripts/{vid}.txt').read_text(encoding='utf-8').split('\n')
    sl = R / f'youtube/slides/{vid}.txt'
    if not sl.exists(): return
    secs = lambda h, m, s: int(h) * 3600 + int(m) * 60 + int(s)
    blocks = collections.defaultdict(list)
    for l in sl.read_text(encoding='utf-8').splitlines():
        m = re.match(r'\[(\d+):(\d\d):(\d\d)\] (.*)', l)
        if m: blocks[secs(*m.groups()[:3]) // 30].append(m[4])
    cnt = collections.Counter(re.sub(r'\W+', '', pt.lower())[:25] for ch in sum(blocks.values(), []) for pt in ch.split(' | '))
    out, used = [], set()
    for l in sp:
        m = re.match(r'\[(\d+):(\d\d):(\d\d)\]', l)
        out.append(l)
        if not m: continue
        b = secs(*m.groups()) // 30; vs, en = [], []
        for chunk in blocks.pop(b, []):
            for part in chunk.split(' | '):
                if re.search(r'[؀-ۿ]{3,}', part):
                    refs = [(int(x), int(y)) for x, y in re.findall(r'[{(](\d{1,3}):(\d{1,3})[})]', part.translate(digs)) if (int(x), int(y)) in Q]
                    for k in refs or [verse_for(part)]:
                        if k and k not in used: used.add(k); vs.append(f'{k[0]}:{k[1]} {Q[k]}')
                elif len(re.findall(r'[A-Za-z]{3,}', part)) >= 4 and part not in en and cnt[re.sub(r'\W+', '', part.lower())[:25]] <= 4: en.append(part)
        if vs or en: out.append('  ⟦اسلاید⟧ ' + ' ؛ '.join(vs) + (' || ' if vs and en else '') + ' / '.join(en[:6]))
    (R / 'youtube/merged').mkdir(exist_ok=True)
    (R / f'youtube/merged/{vid}.txt').write_text('\n'.join(out), encoding='utf-8')


if __name__ == '__main__':
    ids = sys.argv[1:] or [p.stem for p in (R / 'youtube/slides').glob('*.txt')]
    for v in ids: merge(v)
    print(len(ids), 'ویدئو ادغام شد')
