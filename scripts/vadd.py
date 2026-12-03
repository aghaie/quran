"""افزودنِ حکم به method/mizan/verdicts.jsonl از یک فایلِ متنیِ سطری (هر سطر یک حکم، جداکنندهٔ « | »):
  src | واژه | ریشه | لِم‌ها (بی‌اعراب، با «،»؛ «-» = عبارت، بی‌پوششِ لِم) | خوانش | برچسب | گواه‌ها (با «،») | یادداشت
  python3 scripts/vadd.py rows.txt [--dry]
لِمِ بی‌اعراب به همهٔ لِم‌های هم‌صورتِ آن ریشه بسته می‌شود؛ لِمِ با اعراب فقط به خودش؛ اگر پیدا نشد خطا می‌دهد (نوشته نمی‌شود).
برچسب «لغت» = «بیرون از قرآن» (خوانش با پیشوندِ «لغت، نه قرآن:»). همه با by=میزان. یادداشتی که با «خاص» آغاز شود = حکمِ کاربردِ ویژه (scope=خاص)، نه معنای عامِ لِم."""
import json, re, sys, datetime
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import swords as S

N = str.maketrans('أإآٱىةؤئ', 'اااايهوي')
def b(x): return S.bare(x).translate(N)
P = Path(__file__).resolve().parent.parent / 'method/mizan/verdicts.jsonl'
LAB = {'علم', 'ظن قوی', 'ظن', 'ظن ضعیف', 'ناشناخته', 'رد', 'لغت'}

def parse(line):
    f = [x.strip() for x in line.split(' | ')]
    assert len(f) == 8, (len(f), line)
    src, word, root, lems, reading, label, ev, note = f
    assert label in LAB, label
    root = '' if root == '-' else root
    roots = {r for r in {e['root'] for e in S.LEM.values()} if b(r) == b(root)} if root else set()
    if root: assert roots, ('ریشه نیست', root)
    lem = []
    if lems != '-':
        for x in lems.split('،'):
            x = S.nf(x.strip()); exact = x != S.bare(x)  # با اعراب = لِمِ دقیق؛ بی‌اعراب = همهٔ لِم‌های هم‌صورت در ریشه
            hit = [k for k, e in S.LEM.items() if (k == x if exact else b(k) == b(x)) and (not roots or e['root'] in roots)]
            assert hit, ('لِم نیست', x, root)
            lem += hit
    if label == 'لغت': label, reading = 'بیرون از قرآن', 'لغت، نه قرآن: ' + reading
    v = {'dossier': src, 'word': word, 'root': next(iter(roots), ''), 'lem': lem, 'reading': reading, 'by': 'میزان',
         'label': label, 'x': [], 'evidence': [e.strip() for e in ev.split('،') if e.strip()] if ev != '-' else [],
         'claim': '', 'date': str(datetime.date.today())}
    v['scope'] = 'خاص' if (not lem or note.startswith('خاص') or reading.lstrip().startswith('خاص')) else 'عام'  # خاص = کاربرد/عبارتِ ویژه؛ در پوشش شمرده نمی‌شود
    if note != '-': v['note'] = note
    return v

if __name__ == '__main__':
    rows = [parse(l) for l in open(sys.argv[1], encoding='utf-8') if l.strip() and not l.startswith('#')]
    if '--dry' in sys.argv:
        for v in rows: print(v['word'], v['lem'], v['label'])
    else:
        with open(P, 'a', encoding='utf-8') as f:
            for v in rows: f.write(json.dumps(v, ensure_ascii=False) + '\n')
    print(len(rows), 'حکم')
