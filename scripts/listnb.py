"""راهِ ۳ از method/mizan/list-prereg.md: همسایه‌های هم‌پایه (و/أو) در فهرست‌های اسمی.
  python3 scripts/listnb.py cover   شمارِ پوشش
  python3 scripts/listnb.py calib   نمونهٔ واسنجی ← method/mizan/selfdef/list-calib-{blind.txt,key.json}
  python3 scripts/listnb.py apply   ناشناخته‌ها با همسایه‌های شناخته (برای خواندنِ Claude)
"""
import sys, json, re, random, collections, os
sys.path.insert(0, os.path.dirname(__file__))
from selfdef import known, unk, Q  # noqa: E402  (selfdef به ریشهٔ پروژه می‌رود)

EXC = {'PRON', 'REL', 'DEM', 'PN', 'INTG', 'COND', 'T', 'LOC', 'NEG', 'EXP', 'RES'}
CASES = {'NOM', 'ACC', 'GEN'}
W = collections.defaultdict(lambda: collections.defaultdict(list))  # (s,a) → w → segs
for l in open('method/fix/morphology.txt', encoding='utf-8'):
    if l.startswith('#'): continue
    p = l.rstrip('\n').split('\t')
    if len(p) < 4: continue
    s, a, w, _ = map(int, p[0].split(':'))
    tags = p[3].split('|')
    f = dict(x.split(':', 1) for x in tags if ':' in x)
    W[(s, a)][w].append((p[2], tags, f))

def word_info(segs):
    """(lemma, root, case, conj) برای اسمِ محتوایی، یا None. conj=True اگر پیشوندِ و/أو دارد."""
    conj, stem = False, None
    for pos, tags, f in segs:
        if pos == 'P' and 'CONJ' in tags and f.get('LEM') in ('و', 'أَو'): conj = True
        if pos == 'N' and stem is None:
            if tags[0] in EXC or 'PN' in tags or 'PRON' in tags or 'ADJ' in tags: return None
            if 'LEM' not in f or f['LEM'] == 'اللَّه': return None
            stem = (f['LEM'], f.get('ROOT', ''), next((t for t in tags if t in CASES), None))
    return stem + (conj,) if stem else None

def is_aw(segs): return len(segs) == 1 and segs[0][2].get('LEM') == 'أَو'

# زنجیره‌ها
lists = []  # [(ref, [(lem, root)...])]
for k in sorted(W):
    ws = W[k]; idx = sorted(ws); chain = []
    i = 0
    def flush():
        if len(chain) >= 2: lists.append((f'{k[0]}:{k[1]}', [(c[0], c[1]) for c in chain]))
    prev = None
    while i < len(idx):
        segs = ws[idx[i]]
        if is_aw(segs) and prev and i + 1 < len(idx):
            nxt = word_info(ws[idx[i + 1]])
            if nxt and (not prev[2] or not nxt[2] or prev[2] == nxt[2]):
                chain.append(nxt); prev = nxt; i += 2; continue
        info = word_info(segs)
        if info and prev and info[3] and (not prev[2] or not info[2] or prev[2] == info[2]):
            chain.append(info)
        else:
            flush(); chain = [info] if info else []
        prev = info; i += 1
    flush()

NB = collections.defaultdict(set); ROOT = {}; WHERE = collections.defaultdict(set)
for ref, ch in lists:
    for lem, root in ch:
        ROOT[lem] = root; WHERE[lem].add(ref)
        for l2, r2 in ch:
            if l2 != lem and not (root and root == r2): NB[lem].add(l2)

freq = collections.Counter()
for k in W:
    for segs in W[k].values():
        info = word_info(segs)
        if info: freq[info[0]] += 1

def clean(g): return re.sub(r'\s+', ' ', re.sub(r'«[^»]*»|\([^)]*\)|\[[^\]]*\]', '', g)).strip(' :؛،')

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'cover'
    print(len(lists), 'فهرست', file=sys.stderr)
    nouns_known = sorted(l for l in known if freq[l])
    if cmd == 'cover':
        u = [l for l in unk if any(n in known for n in NB[l])]
        print('ناشناخته‌های اسم در فهرست:', sum(1 for l in unk if NB[l]), '| با همسایهٔ شناخته:', len(u))
    elif cmd == 'calib':
        rnd = random.Random(1208)
        pool = [l for l in nouns_known if freq[l] <= 3 and any(n in known for n in NB[l])]
        samp = rnd.sample(pool, 60) if len(pool) > 60 else pool
        print(len(pool), 'نامزد؛', len(samp), 'نمونه', file=sys.stderr)
        key, blind = [], []
        for i, t in enumerate(samp, 1):
            nbs = sorted(n for n in NB[t] if n in known)[:6]
            opts = [t] + rnd.sample([x for x in nouns_known if x != t and x not in NB[t]], 3)
            rnd.shuffle(opts)
            key.append({'id': i, 'target': t, 'answer': 'الف ب ج د'.split()[opts.index(t)], 'opts': opts, 'nbs': nbs})
            blind.append(f'{i}. همسایه‌ها: ' + ' | '.join(clean(known[n]) for n in nbs) + '\n' +
                         '\n'.join(f'   {"الف ب ج د".split()[j]}) {clean(known[o])}' for j, o in enumerate(opts)))
        json.dump(key, open('method/mizan/selfdef/list-calib-key.json', 'w'), ensure_ascii=False, indent=1)
        open('method/mizan/selfdef/list-calib-blind.txt', 'w').write('\n'.join(blind) + '\n')
    elif cmd == 'apply':
        for l in sorted(unk):
            nbs = [n for n in NB[l] if n in known]
            if not nbs: continue
            print(f'== {l} [{", ".join(sorted(WHERE[l]))}] {unk[l][:80]}')
            for n in nbs: print(f'   {n}: {known[n][:70]}')
