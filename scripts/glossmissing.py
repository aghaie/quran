"""حکم‌های زنده‌ای که هنوز معنای کوتاه (method/mizan/glosses.tsv) ندارند.
python3 scripts/glossmissing.py                 → شمار
python3 scripts/glossmissing.py export in.tsv   → ورودیِ Haiku (KEY, لِم, scope, READING؛ دستور: همان دستورِ ساختِ glosses)
python3 scripts/glossmissing.py merge out.tsv   → KEY<TAB>GLOSS را بی‌تکرار به glosses.tsv می‌افزاید (پس از وارسی)
"""
import hashlib, json, re, sys
from pathlib import Path

M = Path(__file__).resolve().parent.parent / 'method/mizan'
G = M / 'glosses.tsv'
have = {l.split('\t', 1)[0] for l in G.read_text().splitlines()} if G.exists() else set()
miss = {}
for l in open(M / 'verdicts.jsonl', encoding='utf-8'):
    v = json.loads(l)
    if v['by'] == 'میزان' and v.get('scope') in ('عام', 'خاص') and v['label'] not in ('رد', 'بیرون از قرآن') and v.get('lem'):
        k = hashlib.sha1(v['reading'].encode()).hexdigest()[:10]
        if k not in have:
            miss.setdefault(k, (v['lem'][0], v['scope'], v['reading'].replace('\n', ' ')))
cmd = sys.argv[1] if len(sys.argv) > 1 else ''
if cmd == 'export':
    Path(sys.argv[2]).write_text(''.join(f'{k}\t{a}\t{b}\t{c}\n' for k, (a, b, c) in miss.items()))
elif cmd == 'merge':
    rows = [l.split('\t') for l in Path(sys.argv[2]).read_text().splitlines() if '\t' in l]
    bad = [r for r in rows if r[0] not in miss or not r[1].strip() or re.search('[يكةى]', r[1])]
    assert not bad, f'ردیفِ نادرست: {bad[:5]}'
    with open(G, 'a', encoding='utf-8') as f:
        f.writelines(f'{k}\t{g.strip()}\n' for k, g in rows)
    print(f'{len(rows)} معنا افزوده شد')
else:
    print(f'{len(miss)} حکمِ زنده بی‌معنای کوتاه (در صفحه‌ها با قاعدهٔ خودکار کوتاه می‌شوند)')
