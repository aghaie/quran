"""ADDهای out-K.tsv را بر سطرهای ext-* می‌نشاند: نسخهٔ کهنه scope=«کهنه»، نسخهٔ نو با dossier=diana-K به ته.
  python3 method/mizan/diana/apply.py [--dry]
skip.txt: شماره‌هایی که Claude رد کرده؛ fix.tsv: «شماره<tab>سطرِ تازه» که جای پیش‌نویس را می‌گیرد.
فایل درست پیش از نوشتن از نو خوانده می‌شود و سطرها با محتوا (dossier+lem+reading) پیدا می‌شوند، نه شماره؛
چون سشنِ قرائت هم‌زمان در verdicts.jsonl می‌نویسد. یک نوشتنِ اتمی (tmp + rename)."""
import json, sys, os, datetime
from pathlib import Path
D = Path(__file__).resolve().parent; P = D.parent / 'verdicts.jsonl'
dry = '--dry' in sys.argv
skip = set((D / 'skip.txt').read_text().split()) if (D / 'skip.txt').exists() else set()
fix = dict(l.split('\t', 1) for l in (D / 'fix.tsv').read_text().splitlines() if '\t' in l) if (D / 'fix.tsv').exists() else {}
snap = [json.loads(l) for l in open(P)]   # فقط برای پیدا کردنِ سطرِ هدف از روی شماره‌ای که در بسته بود
want = {}
for k in range(4):
    f = D / f'out-{k}.tsv'
    if not f.exists(): continue
    for l in f.read_text().splitlines():
        c = l.split('\t')
        if len(c) < 4 or c[2].strip() != 'ADD' or c[0].strip() in skip: continue
        i = c[0].strip(); new = fix.get(i, c[3]).strip()
        v = snap[int(i)]; assert str(v['dossier']).startswith('ext-') and v['label'] == 'بیرون از قرآن', (i, v['dossier'])
        want[(v['dossier'], tuple(v['lem']), v['reading'])] = (k, new)
print(len(want), 'جایگزینی')
if dry:
    for (d, lem, old), (k, new) in want.items(): print(f'— {"، ".join(lem)}\n   کهنه: {old}\n   نو:   لغت، نه قرآن: {new}')
    sys.exit()
L = P.read_text(encoding='utf-8').splitlines()   # خواندنِ تازه، درست پیش از نوشتن
p2 = sum('"p2-0' in l for l in L)
out, add, done = [], [], set()
for l in L:
    v = json.loads(l); key = (v.get('dossier'), tuple(v.get('lem', [])), v.get('reading'))
    if key in want and v.get('scope') != 'کهنه' and key not in done:
        k, new = want[key]; done.add(key)
        nv = dict(v, dossier=f'diana-{k}', reading='لغت، نه قرآن: ' + new, date=str(datetime.date.today()),
                  note=(v.get('note') or '') + '؛ بازنویسی با DIANA (Al-Jallad 2026)')
        v['scope'] = 'کهنه'; v['note'] = (v.get('note') or '') + f'؛ جایگزین با diana-{k}'
        add.append(json.dumps(nv, ensure_ascii=False)); l = json.dumps(v, ensure_ascii=False)
    out.append(l)
assert len(done) == len(want), ('پیدا نشد', set(want) - done)
tmp = P.with_suffix('.tmp'); tmp.write_text('\n'.join(out + add) + '\n', encoding='utf-8'); os.replace(tmp, P)
p2b = sum('"p2-0' in l for l in P.read_text(encoding='utf-8').splitlines())
print(f'{len(add)} سطرِ نو؛ p2: {p2} → {p2b}')
