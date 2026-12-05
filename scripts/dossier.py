"""مواد خامِ یک پروندهٔ میزان را کنار هم می‌گذارد (داوری نمی‌کند).
  python3 scripts/dossier.py طير            همهٔ آیه‌های ریشه (از method/fix/morphology.txt)
  python3 scripts/dossier.py صلب --pos V    فقط فعل‌ها (N اسم، V فعل)
  python3 scripts/dossier.py أول --lemma تَأْوِيل   فقط یک lemma (lemma را از فهرست lemmaها در خروجی بردار)
  python3 scripts/dossier.py test           خودآزمایی
برای هر آیه: متن، lemma و صیغهٔ واژه‌های ریشه، خوانش‌های استاد (verses-videos.md)، و ویدئوهایی که آیه را روی اسلاید آورده‌اند با زمان و گفتارِ همان لحظه (youtube/merged).
ریشه‌ها از Quranic Arabic Corpus v0.4 (نسخهٔ mustafa0x/quran-morphology، GPL)؛ ابزار جست‌وجوست، نه منبع معنا.
پیش از هر ✗ علیه استاد، گفتارِ آمده در بخش «اسلاید و گفتار» را بخوان و پاسخ او را در پرونده بیاور (بند ۶ روال mizan)."""
import collections, json, re, sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
M = R / 'method'

def load_morph():
    W = collections.defaultdict(list)
    for l in open(M / 'fix/morphology.txt', encoding='utf-8'):
        loc, form, pos, feat = l.rstrip('\n').split('\t')
        s, a, w, _ = map(int, loc.split(':'))
        W[(s, a)].append((w, form, pos, feat))
    return W

def load_quran():
    Q = {}
    for l in open(M / 'fix/quran.txt', encoding='utf-8'):
        s, a, t = l.rstrip('\n').split('|', 2); Q[(int(s), int(a))] = t.lstrip('\ufeff')
    return Q

def hits(W, root, pos=None, lemma=None):
    out = collections.OrderedDict()
    for k, segs in W.items():
        for w, form, p, f in segs:
            r = re.search(r'ROOT:([^|]+)', f); lm = re.search(r'LEM:([^|]+)', f)
            if r and r.group(1) == root and (not pos or p == pos) and (not lemma or (lm and lm.group(1) == lemma)):
                out.setdefault(k, []).append((form, p, lm.group(1) if lm else '', f))
    return out

def load_vv():
    V, cur = collections.defaultdict(list), None
    for l in open(M / 'verses-videos.md', encoding='utf-8'):
        m = re.match(r'^## (\d+:\d+)\s*$', l)
        if m: cur = m.group(1); continue
        if cur and l.strip(): V[cur].append(l.rstrip())
    return V

SLIDE = re.compile(r'(?:⟦اسلاید⟧ |؛ )(\d+:\d+) ')
def load_slides():
    """آیه ← [(ویدئو، تاریخ، زمان، گفتارِ همان بند)]"""
    S = collections.defaultdict(list)
    SRC = json.load(open(R / 'youtube/source.json'))  # تاریخِ سخن، نه انتشارِ کوتاه‌ویدئو
    for p in sorted((R / 'youtube/merged').glob('*.txt')):
        lines = p.read_text(encoding='utf-8').splitlines()
        date = (lines[1].split('|')[1].strip() if len(lines) > 1 and '|' in lines[1] else '')
        date = SRC.get(p.stem, {}).get('date', date)
        ts, speech, pending = '', '', []
        for l in lines:
            m = re.match(r'^\[(\d+:\d\d:\d\d)\] (.*)', l)
            if m:
                for row in pending: row[3] += ' ⟶ ' + m.group(2)  # گفتارِ بندِ بعد: توضیح معمولاً پس از نمایشِ اسلاید می‌آید
                ts, speech, pending = m.group(1), m.group(2), []; continue
            if '⟦اسلاید⟧' in l:
                for v in set(SLIDE.findall(l)):
                    row = [p.stem, date, ts, speech]; S[v].append(row); pending.append(row)
    return S

def run(root, pos=None, lemma=None, slides_per_verse=3):
    W, Q = load_morph(), load_quran()
    H = hits(W, root, pos, lemma)
    V, S = load_vv(), load_slides()
    lem = collections.Counter(x[2] for v in H.values() for x in v)
    pc = collections.Counter(x[1] for v in H.values() for x in v)
    print(f'# پرونده‌ساز: ریشهٔ {root}' + (f' · {pos}' if pos else '') + (f' · {lemma}' if lemma else ''))
    print(f'{len(H)} آیه · {sum(pc.values())} واژه · نوع: {dict(pc)}')
    print('lemmaها: ' + '، '.join(f'{k} {n}' for k, n in lem.most_common()))
    for k, ws in H.items():
        v = f'{k[0]}:{k[1]}'
        print(f'\n## {v}\n{Q.get(k, "")}')
        print('واژه‌ها: ' + '، '.join(f'{f} ({p}, {lm})' for f, p, lm, _ in ws))
        rows = V.get(v, [])
        print(f'خوانش‌های استاد ({sum(1 for r in rows if r.startswith("- "))}):' if rows else 'خوانش‌های استاد: —')
        for r in rows: print('  ' + r[:400])
        sl = S.get(v, [])
        if sl:
            print(f'اسلاید و گفتار ({len(sl)} ویدئو؛ {min(slides_per_verse, len(sl))} تای تازه‌تر):')
            for vid, d, ts, sp in sorted(sl, key=lambda x: x[1], reverse=True)[:slides_per_verse]:
                print(f'  - `{vid} [{ts}]` {d}: {sp[:900]}')
    return H

def test():
    W = load_morph()
    assert len(hits(W, 'لسن')) == 24 and sum(map(len, hits(W, 'لسن').values())) == 25
    assert sum(map(len, hits(W, 'صلب', 'V').values())) == 6 and sum(map(len, hits(W, 'صلب', 'N').values())) == 2
    assert len(hits(W, 'خمر')) == 7 and (24, 31) in hits(W, 'خمر')
    S = load_slides(); assert any(x[0] == 'A754hmenrno' for x in S['12:41'])
    print('ok')

if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['test']: test(); sys.exit()
    pos = a[a.index('--pos') + 1] if '--pos' in a else None
    lemma = a[a.index('--lemma') + 1] if '--lemma' in a else None
    run(a[0], pos, lemma)
