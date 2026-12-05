"""کدام سطرِ rows-NN در rev-NN حکم ندارد؟  python3 revgap.py NN"""
import re, sys
n = sys.argv[1]; B = lambda x: re.sub(r'[ً-ْٰـ]', '', x.split(' (')[0].strip())
rows = [l.split(' | ') for l in open(f'rows-{n}.txt') if l.count(' | ') == 7]
rev = [B(l.split(' | ')[0]) for l in open(f'rev-{n}.md') if re.search(r'\| (KEEP|LOWER|EDIT|REJECT)', l)]
j = 0
for r in rows:
    if j < len(rev) and rev[j] in (B(r[3]), B(r[1])): j += 1
    else: print('جا مانده:', ' | '.join(r).strip())
