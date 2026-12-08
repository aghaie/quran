"""rows-NN (گواهِ جفری؛ پیش‌فرض 16 17 18): ردیفِ «بیرون از قرآن»ِ پیشینِ همان لِمِ دقیق ← کهنه، برای سطرهایی که یادداشتشان «جایگزین» است؛ سپس vadd.
  python3 method/mizan/extsweep/jeffapply.py [NN ...] [--dry]"""
import json, sys, subprocess
sys.path.insert(0, 'scripts'); import swords as S
P = 'method/mizan/verdicts.jsonl'
FILES = [f'method/mizan/extsweep/rows-{n}.txt' for n in ([x for x in sys.argv[1:] if x.isdigit()] or (16, 17, 18))]
dry = '--dry' in sys.argv
V = [json.loads(l) for l in open(P, encoding='utf-8') if l.strip()]
n = 0
for f in FILES:
    for line in open(f, encoding='utf-8'):
        c = [x.strip() for x in line.split(' | ')]
        if len(c) != 8 or not c[7].startswith('جایگزین'): continue
        lem = S.nf(c[3])
        sc = 'خاص' if c[3] == 'سُوق' else 'عام'   # سوق جایگزینِ سطرِ خاصِ بازار است، نه سطرِ عامِ ساق
        old = [v for v in V if v['label'] == 'بیرون از قرآن' and v['by'] == 'میزان' and v.get('scope') == sc
               and lem in [S.nf(x) for x in v.get('lem', [])]]
        if len(old) > 1: print('چند ردیف:', c[3], [v['dossier'] for v in old])
        if not old: print('✗ ردیفِ پیشین نیست:', f[-6:-4], c[3])
        for v in old:
            keep = [x for x in v['lem'] if S.nf(x) != lem]
            if keep: v['lem'] = keep; v['note'] = (v.get('note') or '') + f'؛ لِمِ {c[3]} با {c[0]} جدا شد'
            else: v['scope'] = 'کهنه'; v['note'] = (v.get('note') or '') + '؛ جایگزین با ' + c[0]
            n += 1
print(n, 'ردیفِ پیشین کهنه/جدا')
if not dry:
    open(P, 'w', encoding='utf-8').write(''.join(json.dumps(v, ensure_ascii=False) + '\n' for v in V))
    for f in FILES: subprocess.run([sys.executable, 'scripts/vadd.py', f], check=True)
    V = [json.loads(l) for l in open(P, encoding='utf-8') if l.strip()]
    for v in V:   # سوق: جایگزینِ سطرِ خاص (بازار، 25:7 و 25:20)
        if v['dossier'] == 'ext-17' and 'سُوق' in v.get('lem', []) and '25:7' in v['reading'] + ' '.join(v['evidence']): v['scope'] = 'خاص'
    open(P, 'w', encoding='utf-8').write(''.join(json.dumps(v, ensure_ascii=False) + '\n' for v in V))
