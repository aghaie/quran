"""سوره‌های پیش‌خوانده (۲۴، ۷۰، ۹۸–۱۱۴): rev را بر p2/NNN/tr.md می‌نشاند و ترجمهٔ واژه‌نامه‌ای + compare.md را
به پایانِ method/readings/NNN.md می‌افزاید (میانِ دو نشانه؛ دوباره‌اجراشدنی؛ متنِ کهنه دست نمی‌خورد).
  python3 scripts/p2old.py NNN…"""
import re, subprocess, sys
from pathlib import Path
R = Path('method/readings'); A, B = '<!-- p2-old:start -->', '<!-- p2-old:end -->'
FA = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')
for n in sys.argv[1:]:
    D = R / 'p2' / n
    print(subprocess.run(['python3', 'scripts/p2apply.py', str(D)], capture_output=True, text=True).stdout.strip())
    print(subprocess.run(['python3', 'scripts/p2quotes.py', n], capture_output=True, text=True).stdout.strip())
    tr = (D / 'tr.md').read_text().split('## ترجمه', 1)[1].split('\n## ', 1)[0].strip()
    cmp_ = (D / 'compare.md').read_text()
    cmp_ = re.sub(r'^# .*\n', '', cmp_).strip()
    cmp_ = re.sub(r'^## ', '#### ', cmp_, flags=re.M)
    fixes = len([l for l in (D / 'rev.md').read_text().splitlines() if re.match(r'[0-9۰-۹]+ \| ', l)])
    rows = D / 'rows.txt'; nr = len([l for l in rows.read_text().splitlines() if l.count(' | ') == 7]) if rows.exists() else 0
    block = (f'{A}\n## مرحلهٔ ۲ (۱۵ آذر ۱۴۰۵): ترجمه از واژه‌نامه و سنجشِ قرائتِ بالا\n'
             f'پیش‌نویسِ agent فقط از واژه‌نامه، بی دیدنِ قرائتِ بالا؛ ردکنندهٔ جدا {str(fixes).translate(FA)} ایراد گرفت'
             f'{"، " + str(nr).translate(FA) + " حکمِ تازه" if nr else ""} و قرائتِ بالا را با واژه‌نامه سنجید (`p2/{n}/compare.md`). '
             f'**Claude** خلاصهٔ ردکننده و حکم‌های تازه را دید؛ سنجش و ترجمه را سطر به سطر نخواند. جایی که این دو ترجمه ناهم‌سوند، این یکی (واژه‌نامه) مقدم است.\n\n'
             f'### ترجمه (از واژه‌نامه)\n{tr}\n\n### سنجشِ قرائتِ بالا با واژه‌نامه\n{cmp_}\n{B}')
    f = R / f'{n}.md'; t = f.read_text()
    t = re.sub(re.escape(A) + r'.*?' + re.escape(B), lambda m: block, t, flags=re.S) if A in t else t.rstrip() + '\n\n' + block + '\n'
    f.write_text(t)
    o = subprocess.run(['python3', 'scripts/vcheck.py', str(f)], capture_output=True, text=True).stdout.strip().splitlines()
    print(n, o[-1] if o else '')
