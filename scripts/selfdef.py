"""راهِ ۱ و ۲ از method/mizan/selfdef-prereg.md.
  python3 scripts/selfdef.py def     قالب‌های تعریف (وما أدراك/يدريك، يسألونك عن)
  python3 scripts/selfdef.py subst   جفت‌های جانشین در آیه‌های تقریباً یکسان (lemma)
  python3 scripts/selfdef.py calib   نمونهٔ واسنجی + کنترل (بذر ۱۲۰۸) → method/mizan/selfdef/
"""
import sys, json, re, random, difflib, collections, os
os.chdir(os.path.join(os.path.dirname(__file__), '..'))

Q = {}
for l in open('method/fix/quran.txt', encoding='utf-8'):
    s, a, t = l.rstrip('\n').split('|', 2); Q[(int(s), int(a))] = t.lstrip('﻿')

# صرف: هر آیه ← فهرستِ (lemma, root, pos) برای واژه‌های محتوایی
M = collections.defaultdict(list)
for l in open('method/fix/morphology.txt', encoding='utf-8'):
    if l.startswith('#'): continue
    p = l.rstrip('\n').split('\t')
    if len(p) < 4 or p[2] not in ('N', 'V'): continue
    f = dict(x.split(':', 1) for x in p[3].split('|') if ':' in x)
    if 'LEM' not in f: continue
    s, a, w, _ = map(int, p[0].split(':'))
    M[(s, a)].append((f['LEM'], f.get('ROOT', ''), p[2], w))

# حکم‌ها: شناخته = میزان، علم/ظن قوی، عام؛ ناشناخته = ناشناخته و نه شناخته
known, unk = {}, {}
for l in open('method/mizan/verdicts.jsonl', encoding='utf-8'):
    if not l.strip(): continue
    d = json.loads(l)
    if d.get('by') != 'میزان': continue
    for lem in d.get('lem') or []:
        if d['label'] in ('علم', 'ظن قوی') and d.get('scope', 'عام') == 'عام':
            known.setdefault(lem, d['reading'])
        elif d['label'] == 'ناشناخته':
            unk.setdefault(lem, d['reading'])
for k in known: unk.pop(k, None)

def ref(k): return f'{k[0]}:{k[1]}'

def route1():
    out = []
    ks = sorted(Q)
    for i, k in enumerate(ks):
        t = Q[k]
        for m in re.finditer(r'(?:أدراك|يدريك) ما (\S+(?: \S+)?)', t):
            nxt = [ref(j) + ' ' + Q[j] for j in ks[i + 1:i + 4] if j[0] == k[0]]
            out.append({'kind': 'أدراك', 'ref': ref(k), 'x': m.group(1), 'verse': t, 'next': nxt})
        for m in re.finditer(r'يسألونك عن (\S+)', t):
            out.append({'kind': 'يسألونك', 'ref': ref(k), 'x': m.group(1), 'verse': t, 'next': []})
    return out

def route2():
    pairs = []
    keys = [k for k in M if len(M[k]) >= 4]
    idx = collections.defaultdict(set)
    for k in keys:
        for x in {x[0] for x in M[k]}: idx[x].add(k)
    for k in keys:
        a = [x[0] for x in M[k]]
        cand = collections.Counter()
        for x in set(a):
            if len(idx[x]) < 300:
                for j in idx[x]:
                    if j > k: cand[j] += 1
        for j, c in cand.items():
            if c < 3: continue
            b = [x[0] for x in M[j]]
            sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
            if sm.ratio() < 0.75: continue
            for op, i1, i2, j1, j2 in sm.get_opcodes():
                if op == 'replace' and i2 - i1 == 1 and j2 - j1 == 1:
                    A, B = M[k][i1], M[j][j1]
                    if A[2] != B[2]: continue
                    pairs.append({'a': A[0], 'b': B[0], 'ra': A[1], 'rb': B[1], 'pos': A[2],
                                  'refa': ref(k), 'refb': ref(j), 'same_root': A[1] == B[1] and A[1] != ''})
    return pairs

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'subst'
    os.makedirs('method/mizan/selfdef', exist_ok=True)
    if cmd == 'def':
        r = route1()
        json.dump(r, open('method/mizan/selfdef/route1.json', 'w'), ensure_ascii=False, indent=1)
        for o in r: print(o['kind'], o['ref'], o['x'])
        print(len(r), 'مورد', file=sys.stderr)
    elif cmd in ('subst', 'calib'):
        P = route2()
        json.dump(P, open('method/mizan/selfdef/route2.json', 'w'), ensure_ascii=False, indent=1)
        uniq = {(min(p['a'], p['b']), max(p['a'], p['b'])): p for p in P if p['a'] != p['b']}
        diff = [p for p in uniq.values() if not p['same_root']]
        print(len(P), 'جانشینی؛', len(uniq), 'جفتِ یکتا؛', len(diff), 'ناهم‌ریشه', file=sys.stderr)
        kk = [p for p in diff if p['a'] in known and p['b'] in known]
        ku = [p for p in diff if (p['a'] in unk and p['b'] in known) or (p['b'] in unk and p['a'] in known)]
        print('هر دو شناخته:', len(kk), '| یکی ناشناخته، دیگری شناخته:', len(ku), file=sys.stderr)
        if cmd == 'calib':
            rnd = random.Random(1208)
            kk.sort(key=lambda p: (p['a'], p['b']))
            samp = rnd.sample(kk, 60) if len(kk) > 60 else kk
            bypos = collections.defaultdict(list)
            for lem in sorted(known):
                pos = next((x[2] for v in M.values() for x in v if x[0] == lem), None)
                if pos: bypos[pos].append(lem)
            real = {frozenset((p['a'], p['b'])) for p in uniq.values()}
            items = []
            for p in samp:
                items.append(('real', p['a'], p['b']))
                while True:
                    x, y = rnd.sample(bypos[p['pos']], 2)
                    if frozenset((x, y)) not in real: break
                items.append(('ctrl', x, y))
            rnd.shuffle(items)
            key, blind = [], []
            for i, (t, x, y) in enumerate(items, 1):
                key.append({'id': i, 'type': t, 'a': x, 'b': y})
                blind.append(f'{i}. الف: {known[x]}\n   ب: {known[y]}')
            json.dump(key, open('method/mizan/selfdef/calib-key.json', 'w'), ensure_ascii=False, indent=1)
            open('method/mizan/selfdef/calib-blind.txt', 'w').write('\n'.join(blind) + '\n')
            print(len(samp), 'جفتِ واقعی +', len(samp), 'کنترل', file=sys.stderr)
        else:
            for p in ku:
                u, k2 = (p['a'], p['b']) if p['a'] in unk else (p['b'], p['a'])
                print(f"{u} ({p['refa'] if u == p['a'] else p['refb']}) ↔ {k2}: {known[k2][:60]}")
