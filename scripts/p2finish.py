"""پایانِ یک سوره در مرحلهٔ ۲ (از موجِ ۳): rev را می‌نشاند، وارسی می‌کند، {{منشأ}} را پر می‌کند و NNN.md را می‌سازد.
  python3 scripts/p2finish.py NNN موج [--dry]
پیش از آن: rows.txt را با vadd ثبت کن (این اسکریپت فقط --dry می‌زند و اگر rows هنوز ثبت نشده هشدار می‌دهد).
rev-b.md (ردکنندهٔ دوم) اگر هست به rev.md افزوده می‌شود. ایرادی که ننشست (✗) چاپ می‌شود؛ باید دستی دید."""
import re, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
FA = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')
n, wave = sys.argv[1], sys.argv[2]; dry = '--dry' in sys.argv
D = R / 'method/readings/p2' / n
def run(*a):
    p = subprocess.run(a, cwd=R, capture_output=True, text=True); return (p.stdout + p.stderr).strip()
rev = D / 'rev.md'
if (D / 'rev-b.md').exists() and '<!-- rev-b -->' not in rev.read_text():
    rev.write_text(rev.read_text().rstrip() + '\n\n<!-- rev-b -->\n' + (D / 'rev-b.md').read_text())
fixes = [l for l in rev.read_text().splitlines() if re.match(r'[0-9۰-۹]+ \| ', l)]
out = run('python3', 'scripts/p2apply.py', str(D), *(['--dry'] if dry else []))
print(out); bad = out.count('✗')
if not dry: print(run('python3', 'scripts/p2quotes.py', n))
trs = sorted(D.glob('tr*.md'), key=lambda p: int(re.sub(r'\D', '', p.stem) or 1))
for f in trs:
    for c in (['vcheck.py', str(f)], ['trcheck.py', str(f), str(int(n))]):
        o = run('python3', 'scripts/' + c[0], *c[1:])
        if re.search(r'خطا[^:]*: *[1-9]|✗|Error|error', o): print('!', f.name, c[0], o[-400:])
rows = D / 'rows.txt'
nrows = len([l for l in rows.read_text().splitlines() if l.count(' | ') == 7]) if rows.exists() else 0
if nrows:
    src = f'p2-{n}'
    if src not in (R / 'method/mizan/verdicts.jsonl').read_text(): print('! rows.txt هنوز با vadd ثبت نشده')
hrev = D / 'head-rev.md'
nh = len([l for l in hrev.read_text().splitlines() if l.count('|') >= 2 and not set(l) <= set('|- ')]) if hrev.exists() else 0
spans = []
for f in trs:
    vs = [int(m.translate(str.maketrans('۰۱۲۳۴۵۶۷۸۹', '0123456789'))) for m in re.findall(r'^\s*>\s*([0-9۰-۹]+)\s', f.read_text(), re.M)]
    if vs: spans.append(f'{min(vs)}–{max(vs)}'.translate(FA))
k = len(trs)
part = f'{"یک بخش" if k == 1 else str(k).translate(FA) + " بخش (" + "، ".join(spans) + ")"}'
mansha = (f'مرحلهٔ ۲، موجِ {wave.translate(FA)}، ۱۵ آذر ۱۴۰۵؛ {part}. **ترجمه:** {"یک پیش‌نویسِ" if k == 1 else str(k).translate(FA) + " پیش‌نویسِ"} agent فقط از واژه‌نامه؛ '
          f'ردکنندهٔ جدا {str(len(fixes)).translate(FA)} ایراد گرفت{"" if not bad else "، " + str(len(fixes) - bad).translate(FA) + " نشست"}'
          f'{"، و " + str(nrows).translate(FA) + " ناسازگار را با حکمِ خاصِ تازه پوشاند" if nrows else ""}. '
          f'**گزارش:** پیام و یافته‌ها پیش‌نویسِ agentِ پیوندیاب (`p2/{n}/links.md`)؛ ردکننده شمار و تازگی را دوباره گرفت و '
          f'{str(nh).translate(FA)} جا را درست کرد یا پایین آورد (`p2/{n}/head-rev.md`). **Claude** خلاصهٔ ردکننده و هر حکمِ تازه (`rows.txt`) را دید و گزارش را سرهم کرد؛ گزارش و ترجمه را خودش سطر به سطر نخواند (جز ۲۲، ۲۳، ۲۵)، و شمارها بر ردکنندهٔ جدا تکیه دارند (Claude فقط برای چند سوره در ۲۱–۴۱ یک شمارِ برجسته را دوباره گرفت).')
h = (D / 'head.md').read_text()
if '{{منشأ}}' not in h: print('! {{منشأ}} نیست')
if not dry:
    (D / 'head.md').write_text(h.replace('{{منشأ}}', mansha))
    print(subprocess.run(['python3', str(R / 'scripts/p2assemble.py'), n, f'پیوندها: [p2/{n}/links.md](p2/{n}/links.md)؛ ردیه: [p2/{n}/rev.md](p2/{n}/rev.md)، [p2/{n}/head-rev.md](p2/{n}/head-rev.md).'], cwd=R / 'method/readings', capture_output=True, text=True).stdout)
    o = run('python3', 'scripts/vcheck.py', f'method/readings/{n}.md'); print('vcheck', n, o.splitlines()[-1] if o else '')
print(mansha)
