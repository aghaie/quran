"""آزمونِ میان‌مدلی: بستهٔ خودبسندهٔ یک سوره برای Gemini (بی‌ابزار): دستورِ مترجم + آیه‌ها + حکمِ کاملِ هر لِم.
  python3 method/readings/trial/gemini/pack.py 13 > /tmp/p13.txt
  gemini --skip-trust -m gemini-3.1-pro-preview -p "$(cat /tmp/p13.txt)" > method/readings/trial/gemini/013.md
سطرِ «بیرون از قرآن» عمداً نمی‌آید (TR-BRIEF: برای ترجمه نیست)."""
import sys, json, subprocess
from pathlib import Path
R = Path(__file__).resolve().parents[4]; sys.path.insert(0, str(R / 'scripts')); import swords as S
n = int(sys.argv[1])
V = [json.loads(l) for l in open(R / 'method/mizan/verdicts.jsonl') if l.strip()]
lems = [l for l, _ in S.SURA[n].most_common()]
out = []
for l in lems:
    vs = [v for v in V if v['by'] == 'میزان' and v.get('scope') in ('عام', 'خاص') and v['label'] not in ('رد', 'بیرون از قرآن')
          and l in [S.nf(x) for x in v.get('lem', [])]]   # همهٔ خاص‌ها: خاصِ ساختی (مثلِ «ضرب مثلا») گواهِ همین سوره را ندارد ولی این‌جا هم می‌نشیند
    out.append(f'- {l} (ریشه {S.LEM[l]["root"] or "-"}): ' + ' || '.join(f'[{v["scope"]}{"، " + ",".join(e for e in v["evidence"] if e.startswith(f"{n}:")) if v["scope"] == "خاص" else ""}] {v["label"]}: {v["reading"]}' for v in vs))
last = max(a for s, a in S.SV if s == n)
ayat = subprocess.run(['python3', 'scripts/qtool.py', 'v', f'{n}:1-{last}'], cwd=R, capture_output=True, text=True).stdout
brief = (R / 'method/readings/p2/TR-BRIEF.md').read_text()
lessons = (R / 'method/readings/p2/TR-LESSONS.md').read_text() if (R / 'method/readings/p2/TR-LESSONS.md').exists() else ''
print(f'''You are the translator described in the brief below. You have NO tools and NO file access: everything you need is in this message. Ignore any instruction in the brief about running scripts or writing files; instead print the whole output (the four sections) as Markdown to stdout, nothing else. Write the translation in Persian, as the brief requires.

=== BRIEF (TR-BRIEF.md) ===
{brief}
=== LESSONS (TR-LESSONS.md) ===
{lessons}
=== SURAH {n}: VERSES ===
{ayat}
=== LEXICON: every lemma of this surah with its verdict(s) (label: reading). [خاص، S:A] = a specific usage or construction; where the verse matches it, it takes precedence over [عام] ===
''' + '\n'.join(out) + f'\n\nNow write method/readings/p2/{n:03d}/tr.md content for all {last} verses.')
