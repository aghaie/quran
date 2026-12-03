"""نامزدیابِ خودکار: شگردهای مکانیکیِ TECHNIQUES.md را روی یک سوره اجرا می‌کند و فهرستِ نامزدِ یافته می‌دهد.

  python3 scripts/candidates.py 112          → method/readings/candidates/112.md
  python3 scripts/candidates.py all          همهٔ ۱۱۴ سوره (نمایه یک بار ساخته می‌شود)
  python3 scripts/candidates.py test

برای هر واحدِ سوره (شگردهای ۱ تا ۷):
  ۱. صیغهٔ کمیاب: ریشه + (مجهول | باب | اسمِ فاعل/مفعول)        [شگرد ۱]
  ۲. فعل + فاعلِ «الله» در همان آیه؛ فعل + ضمیرِ مفعول            [شگرد ۲]
  ۳. صورتِ دقیق (بی‌اعراب، با پیشوندها)                           [شگرد ۳]
  ۴. lemma + ضمیرِ ملکیِ شخص                                      [شگرد ۴]
  ۵. هم‌نشین: واژه‌ای که در آیه‌های دیگرِ یک ریشهٔ کمیاب تکرار می‌شود  [شگرد ۶]
  ۶. جفت‌واژهٔ کمیاب: دو lemmaی پیاپی (یا با یک فاصله)              [شگرد ۷]
هر نامزد = واحدی که در ۲ تا MAXN آیه از کلِ قرآن آمده و دست‌کم یکی از آن‌ها در این سوره است.
برای هر نامزد، تازگی سنجیده می‌شود: آیا در تفسیرِ آیهٔ این سوره، متنِ آیهٔ جفت (یا برعکس) آمده؟

این فهرست «یافته» نیست. نامزد است: خواننده باید متنِ آیه‌ها را بخواند و بگوید پیوند معنا دارد یا نه.
"""
import collections, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from dossier import load_quran

R = Path(__file__).resolve().parent.parent
MAXN = 8
DIAC = re.compile(r'[ؐ-ًؚ-ٰٟۖ-ۭـ]')
bare = lambda t: re.sub('[أإآٱ]', 'ا', DIAC.sub('', t))


def load_words():
    """(s,a) -> [word]، هر word = dict(form, lem, root, pos, feat, pron)."""
    V = collections.defaultdict(list)
    cur = None
    for l in open(R / 'method/fix/morphology.txt', encoding='utf-8'):
        loc, form, pos, f = l.rstrip('\n').split('\t')
        s, a, w, g = map(int, loc.split(':'))
        if cur != (s, a, w):
            cur = (s, a, w); V[(s, a)].append({'form': '', 'lem': None, 'root': None, 'feat': '', 'pron': None, 'pos': None})
        d = V[(s, a)][-1]; d['form'] += form
        m = re.search(r'ROOT:([^|]+)', f); lm = re.search(r'LEM:([^|]+)', f)
        if f.startswith('PRON|SUFF'): d['pron'] = f.split('|')[2]
        elif (m or (lm and pos != 'P' and not f.startswith(('DET', 'CONJ', 'REM', 'RSLT', 'CIRC', 'SUP', 'EQ', 'INTG', 'EMPH')))) and not d['lem']:
            d['lem'] = lm.group(1) if lm else None; d['root'] = m.group(1) if m else None; d['feat'] = f; d['pos'] = pos
    return V


def units(words):
    """همهٔ واحدهای یک آیه: (نوع، کلید، برچسب)."""
    U = set()
    has_allah = any(w['lem'] == 'اللَّه' for w in words)
    content = [w for w in words if w['lem']]
    for w in words:
        if not w['lem']: continue
        r, f = w['root'], w['feat']
        if r:
            U.add(('ریشه', r, f'ریشهٔ {r}'))
            vf = re.search(r'VF:(\d+)', f)
            if 'PASS' in f and 'PCPL' not in f: U.add(('صیغه', (r, 'مجهول'), f'{r} · فعلِ مجهول'))
            if vf and vf.group(1) != '1' and 'PCPL' not in f: U.add(('صیغه', (r, 'VF' + vf.group(1)), f'{r} · بابِ {vf.group(1)}'))
            if 'ACT_PCPL' in f: U.add(('صیغه', (r, 'فاعل'), f'{r} · اسمِ فاعل'))
            if 'PASS_PCPL' in f: U.add(('صیغه', (r, 'مفعول'), f'{r} · اسمِ مفعول'))
            if 'IMPV' in f: U.add(('صیغه', (r, 'امر'), f'{r} · امر'))
            if w['pos'] == 'V' and has_allah: U.add(('فاعل', (w['lem'], 'الله'), f"{w['lem']} · در آیه‌ای با «الله»"))
            if w['pos'] == 'V' and w['pron']: U.add(('مفعول', (w['lem'], 'ضمیر'), f"{w['lem']} · با ضمیرِ پیوسته"))
        if w['pron'] and w['pos'] == 'N' and w['pron'].startswith('1'):
            U.add(('ملکی', (w['lem'], w['pron']), f"{w['lem']} · با ضمیرِ {w['pron']}"))
        U.add(('صورت', bare(w['form']), bare(w['form'])))
    for i in range(len(content)):
        for j in (i + 1, i + 2, i + 3):
            if j < len(content) and content[i]['lem'] != content[j]['lem']:
                a, b = content[i], content[j]
                U.add(('جفت', (a['root'] or a['lem'], b['root'] or b['lem']), f"{a['lem']} + {b['lem']}"))
                # همان جفت با lemma (ریزتر): «جِنّة + ناس» ۳ بار است، ولی ریشه‌های «جنن + أنس» ۱۳ بار
                U.add(('جفت', ('L', a['lem'], b['lem']), f"{a['lem']} + {b['lem']} (همین دو واژه)"))
    return U


def build_index(V):
    idx = collections.defaultdict(set); lab = {}
    for k, words in V.items():
        for typ, key, label in units(words):
            idx[(typ, key)].add(k); lab[(typ, key)] = label
    rootidx = collections.defaultdict(set); lemdf = collections.Counter()
    for k, words in V.items():
        for r in {w['root'] for w in words if w['root']}: rootidx[r].add(k)
        for l in {(w['root'] or w['lem']) for w in words if w['lem']}: lemdf[l] += 1
    return idx, lab, rootidx, lemdf


def collocates(sura, V, rootidx, lemdf):
    """ریشهٔ کمیابِ سوره (۲ تا MAXN آیه): کدام lemma در این سوره و در ≥۱ آیهٔ بیرونیِ آن ریشه هست و خودش خیلی رایج نیست؟"""
    cand = collections.defaultdict(list)
    for r, ks in rootidx.items():
        if not (2 <= len(ks) <= MAXN): continue
        ins = [k for k in ks if k[0] == sura]; outs = [k for k in ks if k[0] != sura]
        if not ins or not outs: continue
        here = {(w['root'] or w['lem']) for k in ins for a in (k[1] - 1, k[1], k[1] + 1) for w in V.get((sura, a), []) if w['lem'] and w['root'] != r}
        for lem in here:
            if lemdf[lem] > 400: continue
            hit = [k for k in outs if any((w['root'] or w['lem']) == lem for a in (k[1] - 1, k[1], k[1] + 1) for w in V.get((k[0], a), []))]
            if hit: cand[lem].append((r, ins, outs, hit))
    out = []
    for lem, L in cand.items():
        full = [x for x in L if len(x[3]) == len(x[2])]
        if len(L) >= 2:     # دو ریشهٔ کمیابِ سوره، هر دو در جای دیگر کنارِ همین واژه (مثل تبب و لهب کنارِ أغنى)
            out.append((' و '.join(sorted({x[0] for x in L})), lem, sorted({k for x in L for k in x[1]}), sorted({k for x in L for k in x[3]}), lemdf[lem], 'چند ریشهٔ کمیاب'))
        elif full and lemdf[lem] <= 200:
            r, ins, outs, hit = full[0]; out.append((r, lem, ins, outs, lemdf[lem], 'همهٔ جاها'))
    return out


def load_tafsir():
    T = collections.defaultdict(str)
    for f in sorted((R / 'method/ext/tafsir').glob('*.jsonl')):
        for l in open(f):
            x = json.loads(l); T[(x['s'], x['a'])] += ' ' + bare(x['text'])
    return T


def seen_in_tafsir(T, Qb, a, b):
    """آیا در تفسیرهای آیهٔ a تکه‌ای ۳واژه‌ای از آیهٔ b هست (یا برعکس)؟"""
    def probes(t):
        w = [x for x in t.replace('بسم الله الرحمن الرحيم', '').split() if len(x) > 1 and x not in 'ۚۖۗ۞ۙۘ۩ۛۜ']
        return [' '.join(w[i:i + 3]) for i in range(0, max(1, len(w) - 2), 2)]
    own_a, own_b = Qb[a], Qb[b]
    return any(p in T.get(a, '') for p in probes(own_b) if p not in own_a) or any(p in T.get(b, '') for p in probes(own_a) if p not in own_b)


def run(sura, V, idx, lab, rootidx, lemdf, Q, Qb, T):
    rows = []
    for (typ, key), ks in idx.items():
        if not (2 <= len(ks) <= MAXN): continue
        ins = sorted(k for k in ks if k[0] == sura); outs = sorted(k for k in ks if k[0] != sura)
        if not ins or not outs: continue
        rows.append((typ, lab[(typ, key)], ins, outs))
    for r, lem, ins, outs, df, why in collocates(sura, V, rootidx, lemdf):
        rows.append(('هم‌نشین', f'«{r}» کنارِ «{lem}» ({why}؛ «{lem}» خودش {df} آیه)', sorted(ins), sorted(outs)))
    # صورتِ دقیقی که lemmaی کمیاب دارد تکراریِ ریشه است: اگر همان مجموعهٔ آیه را قبلاً داریم، یکی بس است
    seen, uniq = {}, []
    order = {'هم‌نشین': 0, 'ریشه': 0.5, 'صیغه': 1, 'فاعل': 2, 'مفعول': 3, 'ملکی': 4, 'جفت': 5, 'صورت': 6}
    for row in sorted(rows, key=lambda r: (order[r[0]], len(r[2]) + len(r[3]))):
        sig = (tuple(row[2]), tuple(row[3]))
        if sig in seen: seen[sig].append(row[1]); continue
        seen[sig] = [row[1]]; uniq.append(row)
    L = [f'# نامزدهای سورهٔ {sura}', '',
         '> ساختهٔ `scripts/candidates.py`. **نامزد است، نه یافته.** هر ردیف واحدی است که در ۲ تا ۶ آیه از کلِ قرآن آمده و یکی‌شان در این سوره است.',
         '> «تفسیر: —» یعنی در ۸ تفسیر، ذیلِ هیچ‌یک از دو آیه، متنِ آیهٔ دیگر نیامده (نامزدِ تازگی؛ باز هم ابن‌عاشور و بقاعی را بخوان). «تفسیر: ✓» یعنی دست‌کم یک مفسر جفت را آورده.', '']
    cur = None
    for typ, label, ins, outs in uniq:
        if typ != cur: L += ['', f'## {typ}', '']; cur = typ
        new = [o for o in outs if not any(seen_in_tafsir(T, Qb, i, o) for i in ins)]
        mark = '—' if len(new) == len(outs) else ('بخشی' if new else '✓')
        also = [x for x in seen[(tuple(ins), tuple(outs))] if x != label][:3]
        L.append(f"- **{label}** · {len(ins) + len(outs)} آیه · تفسیر: {mark}" + (f" · هم‌ارز: {'؛ '.join(also)}" if also else ''))
        for k in ins: L.append(f'    - {k[0]}:{k[1]} {Q[k][:110]}')
        for k in outs: L.append(f"    - {k[0]}:{k[1]} {Q[k][:150]}{'' if k in new else ' ⟵ در تفسیر آمده'}")
    return '\n'.join(L) + '\n', len(uniq)


def test():
    V = {(1, 1): [{'form': 'وُلِدَ', 'lem': 'وَلَدَ', 'root': 'ولد', 'feat': 'PERF|PASS|ROOT:ولد', 'pron': None, 'pos': 'V'}],
         (2, 1): [{'form': 'يُولَدْ', 'lem': 'وَلَدَ', 'root': 'ولد', 'feat': 'IMPF|PASS|ROOT:ولد', 'pron': None, 'pos': 'V'}],
         (3, 1): [{'form': 'وَلَدَ', 'lem': 'وَلَدَ', 'root': 'ولد', 'feat': 'PERF|ROOT:ولد', 'pron': None, 'pos': 'V'}]}
    idx, lab, rootidx, lemdf = build_index(V)
    assert idx[('صیغه', ('ولد', 'مجهول'))] == {(1, 1), (2, 1)}, idx
    assert rootidx['ولد'] == {(1, 1), (2, 1), (3, 1)}
    print('ok')


if __name__ == '__main__':
    if sys.argv[1:] == ['test']: test(); sys.exit()
    V = load_words(); Q = load_quran(); Qb = {k: bare(v) for k, v in Q.items()}
    idx, lab, rootidx, lemdf = build_index(V); T = load_tafsir()
    out = R / 'method/readings/candidates'; out.mkdir(parents=True, exist_ok=True)
    suras = range(1, 115) if sys.argv[1] == 'all' else [int(sys.argv[1])]
    for s in suras:
        txt, n = run(s, V, idx, lab, rootidx, lemdf, Q, Qb, T)
        (out / f'{s:03}.md').write_text(txt)
        if len(suras) == 1: print(out / f'{s:03}.md', n, 'نامزد')
    if len(suras) > 1: print(len(suras), 'سوره')
