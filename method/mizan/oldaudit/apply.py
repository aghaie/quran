"""حکمِ ردکننده (rev-NN.md) را بر حکم‌های پیشین می‌نشاند.
  python3 method/mizan/oldaudit/apply.py NN [NN…] [--dry]
KEEP: بی‌تغییر. LOWER→ب: نسخهٔ نو با برچسبِ پایین‌تر. EDIT→ب / REJECT→ب: نسخهٔ نو با خوانشِ ردکننده.
نسخهٔ کهنه scope=«کهنه» می‌گیرد (در تاریخچه می‌ماند، در واژه‌نامه نمی‌آید)؛ نسخهٔ نو همان lem و scope را دارد، dossier=audit-NN.
برچسب هرگز بالا نمی‌رود. EDIT/REJECTها برای خواندنِ Claude چاپ می‌شوند. skip-NN.txt: لِم‌هایی که Claude رد کرده (هر سطر یک لِم)."""
import json, re, sys, datetime
from pathlib import Path
D = Path(__file__).resolve().parent; P = D.parent / 'verdicts.jsonl'
RANK = ['ناشناخته', 'ظن ضعیف', 'ظن', 'ظن قوی', 'علم']
LAB = r'(علم|ظن قوی|ظن ضعیف|ظن|ناشناخته)'
B = lambda x: re.sub(r'[ً-ْٰـ]', '', x.split(' (')[0].strip())
dry = '--dry' in sys.argv
V = [json.loads(l) for l in open(P) if l.strip()]
cnt, new = {}, []
for n in [a for a in sys.argv[1:] if a != '--dry']:
    rows = [l.rstrip('\n').split(' | ') for l in open(D / f'rows-{n}.txt') if l.count(' | ') >= 7]
    rev = [l.strip().split(' | ') for l in open(D / f'rev-{n}.md') if re.search(r'\| (KEEP|LOWER|EDIT|REJECT)', l) and l.count(' | ') >= 4]
    skip = set((D / f'skip-{n}.txt').read_text().splitlines()) if (D / f'skip-{n}.txt').exists() else set()
    assert len(rev) == len(rows), f'{n}: rows {len(rows)} ≠ rev {len(rev)}'
    for r, v in zip(rows, rev):
        lem1 = r[3].split('، ')[0]
        assert B(v[0].split('، ')[0]) in (B(lem1), B(r[1])), (n, v[0], r[3])
        kind = re.match(r'[A-Z]+', v[1].strip()).group(); cnt[kind] = cnt.get(kind, 0) + 1
        if kind == 'KEEP' or r[3].split('، ')[0] in skip: continue
        i = int(r[0].split('-')[1]); old = V[i]
        if len(old['lem']) > 1 and '، ' not in r[3]:  # ردکننده فقط لِمِ اول را دیده بود: دستی
            print(f'⚠ چندلِمی، دستی: {n} {old["lem"]} {kind} {v[1]}: {v[3][:160]}'); continue
        m = re.search('→\\s*' + LAB, v[1]); lab = m.group(1) if m else old['label']
        reading = old['reading']
        if kind in ('EDIT', 'REJECT'):
            nr = v[4].strip() if len(v) > 4 else '-'
            m2 = re.search(r'\s*\(' + LAB + r'\)\s*$', nr)
            if m2: nr = nr[:m2.start()].strip(); lab = m.group(1) if m else m2.group(1)
            if nr not in ('', '-'): reading = nr
            print(f'— {n} {kind} {r[3]} [{old["label"]}→{lab}]: {old["reading"][:90]}\n     ← {reading[:140]}\n     دلیل: {v[3][:200]}')
        if RANK.index(lab) > RANK.index(old['label']): lab = old['label']
        nv = dict(old, dossier=f'audit-{n}', reading=reading, label=lab, date=str(datetime.date.today()),
                  note=(old.get('note') or '') + f'؛ بازبینی ({kind}): {v[3]}')
        old['scope'] = 'کهنه'; old['note'] = (old.get('note') or '') + f'؛ جایگزین با audit-{n}'
        new.append(nv)
print(cnt, '→', len(new), 'حکمِ نو')
if not dry:
    with open(P, 'w', encoding='utf-8') as f:
        for v in V + new: f.write(json.dumps(v, ensure_ascii=False) + '\n')
