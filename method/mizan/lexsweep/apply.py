"""rows-NN + rev-NN ← final-NN.txt (ورودیِ vadd).
  python3 method/mizan/lexsweep/apply.py NN
KEEP بی‌تغییر؛ LOWER→ب برچسب را پایین می‌آورد (هرگز بالا نه)؛ EDIT→ب / REJECT→ب خوانش و برچسبِ ردکننده را می‌گذارد و
در یادداشت «ردکننده: …» می‌افزاید. هر EDIT/REJECT برای خواندنِ Claude چاپ می‌شود. override-NN.txt (اختیاری): سطرهای کاملِ
۸ستونی که Claude نوشته؛ جای سطرِ همان لِم را می‌گیرد."""
import re, sys
from pathlib import Path
D = Path(__file__).resolve().parent; n = sys.argv[1]
RANK = ['ناشناخته', 'ظن ضعیف', 'ظن', 'ظن قوی', 'علم']
rows = [l.rstrip('\n').split(' | ') for l in open(D / f'rows-{n}.txt', encoding='utf-8') if l.count(' | ') == 7]
rev = [l.strip().split(' | ') for l in open(D / f'rev-{n}.md', encoding='utf-8') if l.count(' | ') >= 4 and not l.startswith(('#', '`', '|'))]
rev = [r for r in rev if re.match(r'(KEEP|LOWER|EDIT|REJECT)', r[1].strip())]
assert len(rev) == len(rows), f'rows {len(rows)} ≠ rev {len(rev)}'
ov = {}
if (D / f'override-{n}.txt').exists():
    for l in open(D / f'override-{n}.txt', encoding='utf-8'):
        if l.count(' | ') == 7: f = l.rstrip('\n').split(' | '); ov.setdefault(f[3], []).append(f)
out, cnt = [], {}
for r, v in zip(rows, rev):
    _b = lambda x: re.sub(r'[\u064b-\u0652\u0670\u0640]', '', x.split(' (')[0].strip())
    assert _b(v[0]) in (_b(r[3]), _b(r[1])), ('ترتیب', v[0], r[3])
    act = v[1].strip(); kind = re.match(r'[A-Z]+', act).group(); cnt[kind] = cnt.get(kind, 0) + 1
    m = re.search(r'→\s*(علم|ظن قوی|ظن ضعیف|ظن|ناشناخته)', act); lab = m.group(1) if m else None
    if lab and RANK.index(lab) > RANK.index(r[5]): lab = r[5]  # بالا نبر
    if kind == 'LOWER' and lab: r[5] = lab
    elif kind in ('EDIT', 'REJECT'):
        print(f'— {kind} {r[3]}: {r[4]} [{r[5]}]\n   ← {v[4] if len(v) > 4 else ""} [{lab}]\n   دلیل: {v[3]}')
        nr = v[4].strip() if len(v) > 4 else '-'
        m2 = re.search(r'\s*\((علم|ظن قوی|ظن ضعیف|ظن|ناشناخته)\)\s*$', nr)
        if m2:
            nr = nr[:m2.start()].strip()
            if not lab: lab = m2.group(1) if RANK.index(m2.group(1)) <= RANK.index(r[5]) else r[5]
        if nr not in ('', '-'): r[4] = nr
        if lab: r[5] = lab
        r[7] = (r[7] if r[7] != '-' else '') + f'؛ ردکننده ({kind}): {v[3]}'
    out.append(r)
fin = []
for r in out:
    if r[3] in ov: fin += ov.pop(r[3])
    elif r[3] not in {x for x in ov}: fin.append(r)
(D / f'final-{n}.txt').write_text(''.join(' | '.join(r) + '\n' for r in fin), encoding='utf-8')
print(cnt, '→', len(fin), 'سطر در final-' + n)
