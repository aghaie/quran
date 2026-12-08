"""فهرستِ واژه‌های یک سوره برای قرائتِ ۱→۱۱۴، و سنجهٔ پوشش.
  python3 scripts/swords.py 2:1-20     همان برای یک بازهٔ آیه
  python3 scripts/swords.py 1          واژه‌های سورهٔ ۱ در سه دسته: حکم دارد / کمیاب (≤۳۰ آیه) / پرتکرار
  python3 scripts/swords.py stats      پوشش: چند لِم و چند واژه (توکن) حکم دارند
  python3 scripts/swords.py lem رَبّ    همهٔ آیه‌های یک لِم (متنِ آیه)
  python3 scripts/swords.py root عون   همهٔ آیه‌های یک ریشه، با لِمِ هر آیه
  python3 scripts/swords.py co غضب ضلل  آیه‌هایی که همهٔ این ریشه‌ها را با هم دارند (هم‌نشینیِ ریشه‌ها)
  python3 scripts/swords.py near غضب ضلل 2   همان، با پنجرهٔ ±N آیه در یک سوره (ریشه یا لِم)
  python3 scripts/swords.py cons رَبّ       ساخت‌های یک لِم: صیغه، واژهٔ پیش و پس (برای «بر نمونه»: از هر ساخت بخوان)
  python3 scripts/swords.py audit          حکم‌های عامِ علم/ظن قوی برای واژه‌ای که ریشه‌اش ≤۲ آیه دارد: جای نشتِ دانستهٔ بیرونی؛ هر کدام باید آیهٔ ثابت‌کننده داشته باشد
واحدِ شمارش: لِمِ QAC (LEM) برای واژه‌های ریشه‌دار (ROOT) و نام‌های خاص (PN)؛ حرف‌ها و ضمیرها بیرون‌اند.
«حکم دارد» = سطرِ میزان با scope=عام (معنای عامِ لِم، نه کاربردِ ویژه) در verdicts.jsonl که این لِم را در `lem` دارد، با برچسبی جز «رد» و «بیرون از قرآن».
در stats فقط علم/ظن قوی/ظن/ظن ضعیف شمرده می‌شوند؛ «ناشناخته» جدا.
QAC ابزارِ شمارش است، نه منبعِ معنا."""
import collections, json, re, sys, unicodedata
from pathlib import Path

M = Path(__file__).resolve().parent.parent / 'method'
DIAC = re.compile(r'[ً-ْٰـۡۥۦ]')
def bare(x): return DIAC.sub('', x)
def nf(x): return unicodedata.normalize('NFC', x)

LEM = collections.defaultdict(lambda: {'root': '', 'verses': set(), 'tok': 0, 'pos': collections.Counter()})
ROOTV = collections.defaultdict(set)
SURA = collections.defaultdict(collections.Counter)  # sura -> lemma -> tokens
SV = collections.defaultdict(collections.Counter)  # (sura, aya) -> lemma -> tokens
TOK = []  # (s, a, w, lemma, feat) به ترتیبِ متن، برای ساخت‌ها
SUFF = {}  # (s, a, w) -> ضمیرِ پیوسته (مثلاً 2MS)
for l in open(M / 'fix/morphology.txt', encoding='utf-8'):
    loc, form, pos, feat = l.rstrip('\n').split('\t')
    r = re.search(r'ROOT:([^|]+)', feat); m = re.search(r'LEM:([^|]+)', feat)
    sa = tuple(map(int, loc.split(':')[:3]))
    if 'PRON' in feat and 'SUFF' in feat: SUFF[sa] = feat.split('|')[-1]
    elif m and not feat.startswith(('DET', 'CONJ', 'REM', 'RSLT', 'SUP', 'CIRC')):
        TOK.append((*sa, nf(m.group(1)), feat))
    if not (m and (r or feat.startswith(('PN|', 'LEM:', 'NV|')))): continue  # بی‌ریشه: نامِ خاص، اسمِ ساده (ويل، تابوت، سندس)، اسمِ فعل (هيهات)
    s, a = map(int, loc.split(':')[:2]); lem = nf(m.group(1)); root = r.group(1) if r else ''
    e = LEM[lem]; e['root'] = root; e['verses'].add((s, a)); e['tok'] += 1; e['pos'][pos] += 1
    if root: ROOTV[root].add((s, a))
    SURA[s][lem] += 1; SV[(s, a)][lem] += 1

def verdicts(lines=None):  # lines: نسخهٔ دیگری از verdicts.jsonl (progress.py از تاریخچهٔ git)
    V = [json.loads(l) for l in (lines or open(M / 'mizan/verdicts.jsonl', encoding='utf-8')) if l.strip()]
    by_lem, by_root = collections.defaultdict(list), collections.defaultdict(list)
    for v in V:
        if v['label'] in ('رد', 'بیرون از قرآن') or v.get('scope') != 'عام' or v['by'] != 'میزان': continue
        if 'lem' in v: [by_lem[nf(x)].append(v) for x in v['lem']]
        elif v.get('root'): by_root[v['root']].append(v)
    return by_lem, by_root

def has(lem, by_lem, by_root): return by_lem.get(lem) or by_root.get(LEM[lem]['root']) or []

def sura(n, lo=None, hi=None):
    by_lem, by_root = verdicts(); rows = {'حکم دارد': [], 'کمیاب': [], 'پرتکرار': []}
    C = SURA[n] if lo is None else sum((SV[(n, a)] for a in range(lo, hi + 1)), collections.Counter())
    for lem, t in C.most_common():
        e = LEM[lem]; vs = has(lem, by_lem, by_root); nv = len(e['verses'])
        k = 'حکم دارد' if vs else ('کمیاب' if nv <= 30 else 'پرتکرار')
        rows[k].append((lem, e['root'], nv, len(ROOTV[e['root']]), t, '؛ '.join(f"{v['label']}: {v['reading'][:60]}" for v in vs[:2])))
    print(f'# سورهٔ {n}{"" if lo is None else f" آیهٔ {lo}–{hi}"}: {len(C)} لِم (واحد: لِمِ QAC با ریشه؛ «آیه» = شمارِ آیه‌های لِم در کلِ قرآن)')
    for k, rs in rows.items():
        print(f'\n## {k} ({len(rs)})\n| لِم | ریشه | آیهٔ لِم | آیهٔ ریشه | در سوره | حکم |\n|---|---|---|---|---|---|')
        for r in sorted(rs, key=lambda r: r[2]): print('| ' + ' | '.join(map(str, r)) + ' |')

def stats():
    by_lem, by_root = verdicts()
    pos = lambda l: [v for v in has(l, by_lem, by_root) if v['label'] != 'ناشناخته']
    unk = [l for l in LEM if has(l, by_lem, by_root) and not pos(l)]
    lems = [l for l in LEM if pos(l)]
    tok = sum(LEM[l]['tok'] for l in lems); alltok = sum(e['tok'] for e in LEM.values())
    print(f'لِمِ حکم‌دار: {len(lems)} از {len(LEM)} ({100*len(lems)/len(LEM):.1f}٪) · واژه‌های متن (توکن): {tok} از {alltok} ({100*tok/alltok:.1f}٪) · فقط ناشناخته: {len(unk)} لِم')

def lem(x):
    Q = {}
    for l in open(M / 'fix/quran.txt', encoding='utf-8'):
        s, a, t = l.rstrip('\n').split('|', 2); Q[(int(s), int(a))] = t.lstrip('﻿')
    x = nf(x); ks = [x] if (x != bare(x) and x in LEM) else ([k for k in LEM if bare(k) == bare(x)] or [x])  # با اعراب = همان لِم
    for k in ks:
        e = LEM[k]; print(f'# {k} (ریشه {e["root"]}): {len(e["verses"])} آیه، {e["tok"]} بار، {dict(e["pos"])}')
        for v in sorted(e['verses']): print(f'{v[0]}:{v[1]}  {Q[v]}')

def root(r):
    Q = {}
    for l in open(M / 'fix/quran.txt', encoding='utf-8'):
        s, a, t = l.rstrip('\n').split('|', 2); Q[(int(s), int(a))] = t.lstrip('\ufeff')
    ls = {k: e for k, e in LEM.items() if e['root'] == r}
    print(f'# ریشهٔ {r}: {len(ROOTV[r])} آیه · ' + '، '.join(f'{k} {len(e["verses"])}' for k, e in sorted(ls.items(), key=lambda x: -len(x[1]['verses']))))
    for v in sorted(ROOTV[r]): print(f'{v[0]}:{v[1]} [{"، ".join(k for k, e in ls.items() if v in e["verses"])}]  {Q[v]}')

def verses_of(x):
    # لِمِ با اعراب ← همان لِم؛ وگرنه ریشه اگر هست؛ وگرنه لِم‌های هم‌صورت
    x = nf(x)
    if x != bare(x) and x in LEM: return LEM[x]['verses']
    if x in ROOTV: return ROOTV[x]
    ks = [k for k in LEM if bare(k) == bare(x)]
    return set().union(*(LEM[k]['verses'] for k in ks))

def near(a, b, n=0):
    A, B = verses_of(a), verses_of(b)
    ks = sorted(k for k in A if any((k[0], k[1] + d) in B for d in range(-n, n + 1)))
    print(f'# {len(ks)} آیهٔ «{a}» با «{b}» در ±{n} آیه:', '، '.join(f'{x}:{y}' for x, y in ks))

def cons(x):
    x = nf(x); idx = [i for i, t in enumerate(TOK) if t[3] == x or (x == bare(x) and bare(t[3]) == x)]
    KEEP = re.compile(r'^(PERF|IMPF|IMPV|PASS|VF:\d+|ACT_PCPL|PASS_PCPL|VN|ADJ|INDEF|NOM|ACC|GEN)$')
    vf = collections.Counter(' '.join(t for t in TOK[i][4].split('|') if KEEP.match(t)) for i in idx)
    same = lambda i, j: TOK[j][:2] == TOK[i][:2]
    nxt = collections.Counter(TOK[i + 1][3] for i in idx if i + 1 < len(TOK) and same(i, i + 1))
    prv = collections.Counter(TOK[i - 1][3] for i in idx if i and same(i, i - 1))
    suf = collections.Counter(SUFF.get(TOK[i][:3], '—') for i in idx)
    print(f'# {x}: {len(idx)} بار'); f = lambda c: '، '.join(f'{k} {n}' for k, n in c.most_common(15))
    print('صیغه:', f(vf)); print('ضمیرِ پیوسته:', f(suf)); print('پس از آن:', f(nxt)); print('پیش از آن:', f(prv))

def audit():
    """واژهٔ کم‌کاربرد با برچسبِ استوار: یک گواه = حداکثر ظن، مگر آیه خودش تعریف کند. این‌ها را دستی بخوان."""
    n = 0
    for l in open(M / 'mizan/verdicts.jsonl', encoding='utf-8'):
        v = json.loads(l) if l.strip() else None
        if not v or v['by'] != 'میزان' or v.get('scope') != 'عام' or v['label'] not in ('علم', 'ظن قوی'): continue
        ls = [nf(k) for k in v.get('lem', []) if nf(k) in LEM]
        if not ls: continue
        nv = len(set().union(*(LEM[k]['verses'] for k in ls))); rs = {LEM[k]['root'] for k in ls} - {''}
        nr = len(set().union(*(ROOTV[r] for r in rs))) if rs else nv
        if nr <= 2: n += 1; print(f"[{v['label']}] {v['word']} (لِم {nv} آیه، ریشه {nr}) {v['dossier']} | {v['reading']} | {'، '.join(v['evidence'][:4])} | {v.get('note') or '—'}")
    print(f'# {n} حکم')

def test():
    assert nf('رَبّ') in SURA[1] and LEM[nf('رَبّ')]['root'] == 'ربب' and len(LEM[nf('رَبّ')]['verses']) > 800
    assert SURA[114][nf('وَسْواس')] == 1 and len(LEM[nf('خَنّاس')]['verses']) == 1 and nf('فَصَّلَ') in LEM and 'جَهَنَّم' in [bare(k) and k for k in LEM if bare(k)=='جهنم']
    assert sorted(set.intersection(ROOTV['غضب'], ROOTV['ضلل'])) == [(1, 7), (5, 60)]
    assert (1, 7) in verses_of('غضب') and (1, 7) in verses_of('ضلل')
    print('ok')

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: print(__doc__)
    elif a[0] == 'stats': stats()
    elif a[0] == 'lem': lem(a[1])
    elif a[0] == 'root': root(a[1])
    elif a[0] == 'near': near(a[1], a[2], int(a[3]) if len(a) > 3 else 0)
    elif a[0] == 'cons': cons(a[1])
    elif a[0] == 'co':
        ks = sorted(set.intersection(*(ROOTV[r] for r in a[1:]))); print(f'# {len(ks)} آیه:', '، '.join(f'{x}:{y}' for x, y in ks))
    elif a[0] == 'audit': audit()
    elif a[0] == 'test': test()
    elif ':' in a[0]:
        n, r = a[0].split(':'); lo, hi = (r.split('-') + [r])[:2]; sura(int(n), int(lo), int(hi))
    else: sura(int(a[0]))
