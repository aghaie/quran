"""method/mizan/verdicts.jsonl → (۱) جدولِ خلاصه در method/mizan.md (میان نشانگرها)، (۲) method/quran-lexicon.md: واژه‌نامهٔ سنجیدهٔ قرآنی (فقط علم و ظن قوی).
اجرا: python3 scripts/mbuild.py
برچسب‌ها: علم · ظن قوی · ظن · ظن ضعیف · رد · بیرون از قرآن"""
import collections, json, re
from pathlib import Path
M = Path(__file__).resolve().parent.parent / 'method'
LABELS = ['علم', 'ظن قوی', 'ظن', 'ظن ضعیف', 'ناشناخته', 'رد', 'بیرون از قرآن']
V = [json.loads(l) for l in open(M / 'mizan/verdicts.jsonl', encoding='utf-8') if l.strip()]
for v in V: assert v['label'] in LABELS and v['by'] in ('استاد', 'سنت', 'میزان'), v
fa = lambda s: s.translate(str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹'))
refs = lambda xs: '، '.join(fa(x) for x in xs)

# ۱) جدول خلاصه
rows = ['| # | واژه | خوانش | از | برچسب | ✗ در |', '|---|---|---|---|---|---|']
for v in V: rows.append(f"| {fa(str(v['dossier']))} | {v['word']} | {v['reading']} | {v['by']} | **{v['label']}** | {refs(v['x']) or '—'} |")
c = collections.Counter((v['by'], v['label']) for v in V)
stat = ' · '.join(f"{by}: " + '، '.join(f"{l} {fa(str(c[(by, l)]))}" for l in LABELS if c[(by, l)]) for by in ('استاد', 'سنت', 'میزان'))
block = f"<!-- verdicts:start (ساخته‌شده با scripts/mbuild.py از mizan/verdicts.jsonl؛ دستی ویرایش نکن) -->\n{fa(str(len(V)))} حکم · {stat}\n\n" + '\n'.join(rows) + '\n<!-- verdicts:end -->'
p = M / 'mizan.md'; s = p.read_text(encoding='utf-8')
s = re.sub(r'<!-- verdicts:start.*?<!-- verdicts:end -->', lambda _: block, s, flags=re.S)
p.write_text(s, encoding='utf-8')

# ۲) واژه‌نامهٔ قرآنی
out = ['# واژه‌نامهٔ سنجیدهٔ قرآنی', '',
       'فقط خوانش‌هایی که از میزان (`mizan.md`) با برچسبِ **علم** یا **ظن قوی** گذشته‌اند، هر کدام با گواه‌های قرآنی‌اش. ستونِ «از» نشان می‌دهد خوانش نخست از کجا آمد، ولی داوری با قرآن است.',
       'ساخته‌شده با `python3 scripts/mbuild.py`؛ دستی ویرایش نکن. رد‌شده‌ها و ظن‌های ضعیف در `mizan.md` هستند.', '']
by_w = collections.OrderedDict()
for v in V:
    if v.get('scope') == 'کهنه': continue  # جایگزین‌شده؛ فقط در verdicts.jsonl و جدولِ mizan.md می‌ماند
    if v['label'] in ('علم', 'ظن قوی'): by_w.setdefault((v['word'], v['root']), []).append(v)
for (w, r), vs in by_w.items():
    out.append(f"## {w} ({' '.join(r)}) — پروندهٔ {fa(str(vs[0]['dossier']))}")
    for v in vs: out.append(f"- **{v['label']}:** {v['reading']} — گواه: {refs(v['evidence'])}" + (f" · از {v['by']} {v['claim']}" if v['by'] != 'میزان' else ''))
    out.append('')
(M / 'quran-lexicon.md').write_text('\n'.join(out), encoding='utf-8')
print(len(V), 'حکم ·', sum(map(len, by_w.values())), 'در واژه‌نامه')
