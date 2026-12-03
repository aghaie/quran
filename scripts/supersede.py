"""جایگزین ← کهنه (حکمِ چندلِمی: فقط جداسازیِ لِم): python3 scripts/supersede.py rows.txt r006 [--dry]"""
import json, re, sys
sys.path.insert(0, 'scripts'); import swords as S
SRC = sys.argv[2]  # مثلاً r006
P = 'method/mizan/verdicts.jsonl'
V = [json.loads(l) for l in open(P) if l.strip()]
norm = lambda t: re.sub(r'[\s«»‹›…:،؛.]+', ' ', t).strip()
hits, miss = [], []
for line in open(sys.argv[1]):
    f = [x.strip() for x in line.split(' | ')]
    if len(f) != 8 or 'جایگزین' not in f[7]: continue
    m = re.search(r'جایگزینِ? (?:حکمِ? )?(?:دومِ? )?[«(]?(.+?)(?:…|»|\)|؛|$)', f[7]); pre = norm(m.group(1))[:18] if m else ''
    lem = S.nf(f[3])
    c = [i for i, v in enumerate(V) if v['dossier'] != SRC and v['by'] == 'میزان' and v.get('scope') == 'عام' and lem in [S.nf(x) for x in v.get('lem', [])]]
    pick = [i for i in c if pre and norm(V[i]['reading']).startswith(pre[:12])]
    if len(pick) != 1: pick = c if len(c) == 1 else []
    (hits if pick else miss).append((lem, pre, pick, [V[i]['reading'][:50] for i in c]))
    for i in pick:
        keep = [x for x in V[i]['lem'] if S.nf(x) != lem]
        if keep:  # حکمِ چندلِمی: فقط لِمِ جایگزین‌شده جدا می‌شود؛ حکم برای لِم‌های دیگر عام می‌ماند
            V[i]['lem'] = keep; V[i]['note'] = (V[i].get('note') or '') + f'؛ لِمِ {f[3]} با {SRC} جدا شد'
        else:  # کهنه = جایگزین‌شده؛ در تاریخچه می‌ماند، در واژه‌نامه و پوشش نمی‌آید (پ105)
            V[i]['scope'] = 'کهنه'; V[i]['note'] = (V[i].get('note') or '') + '؛ جایگزین با ' + SRC
for h in hits: print('✓', h[0], '←', V[h[2][0]]['reading'][:60])
for m in miss: print('✗', m)
if '--dry' not in sys.argv: open(P, 'w').write(''.join(json.dumps(v, ensure_ascii=False) + '\n' for v in V))
