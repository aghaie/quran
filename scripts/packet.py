"""بستهٔ خامِ یک سوره برای قرائت: همه‌چیزِ لازم در یک فایل، تا قرائت‌کننده (Claude یا agent) از حافظه کار نکند.

  python3 scripts/packet.py 70        → method/readings/packets/070.md
  python3 scripts/packet.py 70 --stdout

بخش‌ها: متن؛ واژه‌های کمیابِ سوره با همهٔ جاهای دیگرشان؛ قوی‌ترین پیوندهای شبکه برای هر آیه؛
خوانش‌های استاد (verses-videos.md)؛ داوری‌های میزان که به این سوره ارجاع دارند؛ چکیدهٔ تفسیرهایی که دانلود شده‌اند.
"""
import collections, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from dossier import load_morph, load_quran

R = Path(__file__).resolve().parent.parent
TAF = R / 'method/ext/tafsir'
TAF_ORDER = ['nazam-al-durar-al-biqa-i', 'ar-tafseer-tahrir-al-tanwir', 'tafsir-al-razi', 'al-kashshaf-al-zamakhshari',
             'ar-tafsir-al-tabari', 'ar-tafsir-ibn-kathir', 'ar-tafseer-al-qurtubi', 'tafsir-al-alusi']
TAF_NAME = {'nazam-al-durar-al-biqa-i': 'بقاعی', 'ar-tafseer-tahrir-al-tanwir': 'ابن‌عاشور', 'tafsir-al-razi': 'رازی',
            'al-kashshaf-al-zamakhshari': 'زمخشری', 'ar-tafsir-al-tabari': 'طبری', 'ar-tafsir-ibn-kathir': 'ابن‌کثیر',
            'ar-tafseer-al-qurtubi': 'قرطبی', 'tafsir-al-alusi': 'آلوسی'}


def root_index(W):
    idx = collections.defaultdict(set)
    for k, segs in W.items():
        for w, form, p, f in segs:
            m = re.search(r'ROOT:([^|]+)', f)
            if m: idx[m.group(1)].add(k)
    return idx


def edges_for(sura, top=4):
    E = collections.defaultdict(list)
    p = R / 'method/net/edges.tsv'
    if not p.exists(): return E
    for l in list(open(p))[1:]:
        a, b, w, ph, ls = l.rstrip('\n').split('\t')
        for x, y in ((a, b), (b, a)):
            if x.split(':')[0] == str(sura) and len(E[x]) < top: E[x].append((y, w, ph, ls))
    return E


def teacher(sura):
    out, cur = collections.defaultdict(list), None
    for l in open(R / 'method/verses-videos.md'):
        m = re.match(r'^## (\d+):(\d+)', l)
        if m: cur = f'{m.group(1)}:{m.group(2)}' if int(m.group(1)) == sura else None; continue
        if cur and l.startswith('  - ') and 'قاعده‌ها' not in l: out[cur].append(l.strip()[2:])
    return out


def verdicts(sura):
    out = []
    for l in open(R / 'method/mizan/verdicts.jsonl'):
        v = json.loads(l)
        refs = [e for e in v.get('evidence', []) + v.get('x', []) if e.split(':')[0] == str(sura)]
        if refs: out.append((refs, v))
    return out


def tafsirs(sura, maxc=700):
    T, seen = {}, set()
    for slug in TAF_ORDER:
        f = TAF / f'{slug}.jsonl'
        if not f.exists(): continue
        for l in open(f):
            x = json.loads(l)
            if x['s'] == sura and x['text']:
                h = (slug, x['text'][:200])
                if h in seen: continue   # چند آیه با یک متنِ مشترک (طبری بند را یک‌جا شرح می‌دهد)
                seen.add(h)
                T.setdefault(f"{x['s']}:{x['a']}", []).append((TAF_NAME[slug], re.sub(r'\s+', ' ', x['text'])[:maxc]))
    return T


def build(sura):
    W, Q = load_morph(), load_quran()
    ayat = sorted(a for s, a in Q if s == sura)
    ridx = root_index(W)
    L = [f'# بستهٔ سورهٔ {sura} ({len(ayat)} آیه)', '',
         '> مادهٔ خام برای قرائت. هر ادعا در قرائت باید به یکی از این‌ها یا به وارسیِ تازه با `quran.txt` تکیه کند، نه به حافظه.', '']
    L += ['## ۱. متن', ''] + [f'**{a}** {Q[(sura, a)]}' for a in ayat] + ['']
    # واژه‌های کمیاب
    rows = []
    seen = set()
    for a in ayat:
        for w, form, p, f in W[(sura, a)]:
            m = re.search(r'ROOT:([^|]+)', f)
            if not m or m.group(1) in seen: continue
            r = m.group(1); seen.add(r)
            n = len(ridx[r])
            if n <= 25:
                inside = sorted(x[1] for x in ridx[r] if x[0] == sura)
                others = sorted(x for x in ridx[r] if x[0] != sura)
                rows.append((n, r, form, inside, others))
    rows.sort()
    L += ['## ۲. ریشه‌های کمیاب (≤۲۵ آیه در کلِ قرآن)', '', '| ریشه | نمونه | کلِ آیه‌ها | در این سوره | جاهای دیگر |', '|---|---|---|---|---|']
    for n, r, form, ins, oth in rows:
        L.append(f'| {r} | {form} | {n} | {", ".join(map(str, ins))} | {" ".join(f"{s}:{a}" for s, a in oth[:16])}{" …" if len(oth) > 16 else ""} |')
    L += ['', 'متنِ جاهای دیگرِ کمیاب‌ترین‌ها (≤۵):', '']
    for n, r, form, ins, oth in rows:
        if n <= 5:
            for s, a in oth: L.append(f'- `{r}` {s}:{a} {Q[(s, a)]}')
    # شبکه
    E = edges_for(sura)
    L += ['', '## ۳. قوی‌ترین پیوندهای شبکه (هر آیه، ۴ تا؛ از `method/net/edges.tsv`)', '']
    for a in ayat:
        k = f'{sura}:{a}'
        if E.get(k):
            L.append(f'**{k}**')
            for y, w, ph, ls in E[k]:
                s, aa = map(int, y.split(':'))
                L.append(f'- {y} (وزن {w}، عبارت {ph}) [{ls}] {Q[(s, aa)][:140]}')
    # استاد
    T = teacher(sura)
    L += ['', '## ۴. خوانش‌های استاد (از `verses-videos.md`)', '']
    L += [f'- **{k}** {x}' for k in sorted(T, key=lambda k: int(k.split(':')[1])) for x in T[k]] or ['— استاد این سوره را شرح نداده.']
    # میزان
    V = verdicts(sura)
    L += ['', '## ۵. داوری‌های میزان که به این سوره ارجاع دارند', '']
    L += [f'- [{", ".join(r)}] {v["word"]}: {v["reading"]} — **{v["label"]}** ({v["by"]}، پروندهٔ {v["dossier"]})' for r, v in V] or ['—']
    # تفسیر
    TF = tafsirs(sura)
    L += ['', '## ۶. تفسیرهای کلاسیک (چکیده، ۷۰۰ نویسهٔ نخست؛ فقط برای سنجیدنِ «تازگی»، نه برای معنا)', '']
    if not TF: L.append('— هنوز دانلود نشده.')
    for a in ayat:
        for name, t in TF.get(f'{sura}:{a}', []): L.append(f'- **{sura}:{a} {name}:** {t}')
    return '\n'.join(L) + '\n'


def test():
    out = build(108)  # کوثر: ۳ آیه
    assert '## ۱. متن' in out and '**3**' in out and 'كوثر' in out.replace('ٱ', 'ا') or 'الكوثر' in out, out[:400]
    print('ok')


if __name__ == '__main__':
    if sys.argv[1:] == ['test']: test(); sys.exit()
    s = int(sys.argv[1]); txt = build(s)
    if '--stdout' in sys.argv: print(txt)
    else:
        d = R / 'method/readings/packets'; d.mkdir(parents=True, exist_ok=True)
        (d / f'{s:03}.md').write_text(txt); print(d / f'{s:03}.md', len(txt), 'نویسه')
