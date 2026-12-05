"""وصله‌های patch-NAME.tsv را بر NNN.md می‌نشاند. python3 method/readings/propagate2/apply.py NAME… 
سطرهای لِمِ صَلاة که ‹نماز› را برمی‌دارند رد می‌شوند (حکمِ خاصِ r002 زنده است)."""
import sys, unicodedata as U, collections
from pathlib import Path
R = Path('method/readings'); D = R / 'propagate2'
log = open(D / 'applied.log', 'a')
for name in sys.argv[1:]:
    P = [l.rstrip('\n').split('\t') for l in open(D / f'patch-{name}.tsv') if l.count('\t') >= 4]
    F = collections.defaultdict(list)
    for p in P: F[p[0].split('/')[-1]].append(p)
    ok = bad = sk = 0
    for f, ps in F.items():
        t = (R / f).read_text()
        for p in ps:
            if U.normalize('NFC', p[2]).startswith('صَلاة') and 'نماز' in p[3]: sk += 1; log.write(f'skip {name} {p[1]} صلاة\n'); continue
            if t.count(p[3]) != 1: bad += 1; log.write(f'✗ {name} {f} {p[1]} {t.count(p[3])} «{p[3][:50]}»\n'); continue
            t = t.replace(p[3], p[4]); ok += 1
        (R / f).write_text(t)
    print(name, 'ok', ok, 'fail', bad, 'skip', sk)
