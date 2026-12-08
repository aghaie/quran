"""وصله‌های loan/patch-K.tsv را بر NNN.md می‌نشاند؛ فقط در بخشِ ترجمهٔ کنونی (پیشاپیش‌خوانده‌ها: پس از سرفصلِ ترجمهٔ واژه‌نامه‌ای).
  python3 method/readings/loan/apply.py K… [--dry]   (از ریشهٔ پروژه)
زیررشته باید در آن بخش یکتا باشد، وگرنه رد و در applied.log ثبت می‌شود."""
import sys, collections
from pathlib import Path
R = Path(__file__).resolve().parents[3]; D = Path(__file__).parent
NEWTR = '### ترجمه (از واژه‌نامه)'
dry = '--dry' in sys.argv
log = open(D / 'applied.log', 'a')
for k in [a for a in sys.argv[1:] if a != '--dry']:
    P = [l.rstrip('\n').split('\t') for l in open(D / f'patch-{k}.tsv', encoding='utf-8') if l.count('\t') >= 4]
    F = collections.defaultdict(list)
    for p in P: F[p[0]].append(p)
    ok = bad = 0
    for f, ps in F.items():
        s = (R / f).read_text()
        i = s.index(NEWTR) if NEWTR in s else 0
        head, t = s[:i], s[i:]
        for p in ps:
            n = t.count(p[3])
            if n != 1 or p[3] == p[4]:
                bad += 1; log.write(f'✗ {k} {p[1]} {n} «{p[3][:60]}»\n'); continue
            t = t.replace(p[3], p[4]); ok += 1
        if not dry: (R / f).write_text(head + t)
    print(k, 'ok', ok, 'fail', bad, '(dry)' if dry else '')
