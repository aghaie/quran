"""نامزدهای نشتِ هم‌ریشهٔ فارسی‌شده: لِمی که صورتِ عربی‌اش (بی‌اعراب، ة←ه، بی‌ال) در متنِ فارسیِ ترجمه‌ها (بیرون از «…» و ‹…›) آمده.
  python3 method/readings/trial/codex/loan/cands.py → cands.tsv (لِم، ریشه، صورتِ فارسی، شمار در ترجمه‌ها، چند نمونهٔ سوره، حکمِ عام)"""
import re, sys, json, glob, collections
from pathlib import Path
R = Path(__file__).resolve().parents[5]; sys.path.insert(0, str(R / 'scripts')); import swords as S
D = Path(__file__).parent
fa = collections.Counter(); where = collections.defaultdict(set)
for f in sorted(glob.glob(str(R / 'method/readings/[0-9][0-9][0-9].md'))):
    for l in open(f, encoding='utf-8'):
        if not l.startswith('> '): continue
        t = re.sub(r'«[^»]*»|‹[^›]*›|\[[^\]]*\]', ' ', l)
        for w in re.findall(r'[؀-ۿ‌]+', t):
            w = w.replace('‌', ''); fa[w] += 1; where[w].add(Path(f).stem)
N = str.maketrans({'ة': 'ه', 'ى': 'ی', 'ي': 'ی', 'ك': 'ک', 'أ': 'ا', 'إ': 'ا', 'آ': 'آ', 'ٱ': 'ا'})
by_lem, by_root = S.verdicts()
rows = []
for lem, e in S.LEM.items():
    b = S.bare(lem).translate(N).replace('ء', '')
    if len(b) < 3: continue
    forms = {b, b.removeprefix('ال')}
    if b.endswith('ه'): forms |= {b[:-1] + 'ه', b[:-1] + 'ت'}
    hit = {f: fa[f] for f in forms if fa[f] and len(f) >= 3}
    if not hit: continue
    vs = S.has(lem, by_lem, by_root)
    if not vs: continue
    f, c = max(hit.items(), key=lambda x: x[1])
    rows.append((c, lem, e['root'], f, ' '.join(sorted(where[f])[:6]), ' || '.join(f"{v['label']}: {v['reading']}" for v in vs[:2]).replace('\t', ' ').replace('\n', ' ')))
rows.sort(reverse=True)
with open(D / 'cands.tsv', 'w', encoding='utf-8') as o:
    o.write('لِم\tریشه\tصورتِ فارسی\tشمار\tسوره‌ها\tحکم\n')
    for c, lem, r, f, w, v in rows: o.write(f'{lem}\t{r}\t{f}\t{c}\t{w}\t{v}\n')
print(len(rows), 'نامزد')
