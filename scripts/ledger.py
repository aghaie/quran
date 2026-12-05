"""آزمونِ «دفترِ جاها»: همهٔ جاهای چند واژه با حکم‌هایشان، برای خوانندهٔ کور (method/mizan/ledger/PREREG.md).
  python3 scripts/ledger.py   → in-1.txt و in-2.txt برای خواننده، و key.tsv برای داور (خواننده نباید ببیند)
حکم‌ها از نسخهٔ روزِ آزمونِ نشستن خوانده می‌شوند، نه نسخهٔ امروز."""
import collections, json, random, re, subprocess
from swords import LEM, M, TOK, nf
REV, SEED, CAP = '4fce541^', 14050914, 150
D = M / 'mizan/ledger'
Q = {}
for l in open(M / 'fix/quran.txt', encoding='utf-8'):
    s, a, t = l.rstrip('\n').split('|', 2); Q[int(s), int(a)] = t.lstrip('﻿').split()
G = collections.defaultdict(list)
for l in subprocess.run(['git', 'show', REV + ':method/mizan/verdicts.jsonl'], capture_output=True, text=True, cwd=M.parent).stdout.splitlines():
    v = json.loads(l)
    if v['by'] == 'میزان' and v.get('scope') in ('عام', 'خاص') and v['label'] not in ('رد', 'بیرون از قرآن'):
        for k in v.get('lem', []): G[nf(k)].append(v)
occ = collections.defaultdict(list)
for s, a, w, k, f in TOK: occ[k].append((s, a, w))
F = M / 'mizan/fit'
seen = {nf(l.split()[1]) for p in F.glob('pack-*.md') for l in open(p, encoding='utf-8') if l.startswith('## ')}
hit = {nf(l.split('|')[0].strip()) for p in F.glob('out-*.md') for l in open(p, encoding='utf-8') if l.count('|') >= 3}
ok = collections.defaultdict(list)
for l in open(F / 'PROPOSALS.md', encoding='utf-8'):
    c = [x.strip() for x in l.split('|')]
    if len(c) > 4 and c[3].startswith('پذیرفته'): ok[nf(c[1])].append((c[2], c[4]))
size = lambda k: len(occ[k]) <= CAP and G[k]
known, clean = sorted(k for k in ok if size(k)), sorted(k for k in seen - hit if size(k))
R = random.Random(SEED)
K, C = R.sample(known, 10), R.sample(clean, 10)
L = K + C; R.shuffle(L)
if __name__ == '__main__':
    print(len(seen), 'آزموده؛ نامزدِ ایراددار', len(known), '؛ نامزدِ سالم', len(clean), '(تا', CAP, 'بار)')
    for i in (1, 2):
        out = []
        for k in L[i - 1::2]:
            out.append(f'\n## {k} — {len(occ[k])} جا')
            for n, v in enumerate(sorted(G[k], key=lambda v: v['scope'] != 'عام'), 1):
                out.append(f"حکمِ {n} ({v['scope']}): {v['reading']}")
            for s, a, w in occ[k]:
                q = Q[s, a]; lo, hi = (0, len(q)) if len(q) <= 32 else (max(0, w - 16), w + 15)
                out.append(f"{s}:{a}:{w}  {'… ' if lo else ''}{' '.join(q[lo:hi])}{' …' if hi < len(q) else ''}")
        (D / f'in-{i}.txt').write_text('\n'.join(out)); print(f'in-{i}', sum(len(occ[k]) for k in L[i - 1::2]), 'جا', len('\n'.join(out)), 'نویسه')
    with open(D / 'key.tsv', 'w', encoding='utf-8') as f:
        for k in L: f.write(f"{k}\t{'ایراددار' if k in K else 'سالم'}\t{len(occ[k])}\t{' ؛ '.join(x + ' ← ' + y for x, y in ok.get(k, [])) if k in K else ''}\n")
