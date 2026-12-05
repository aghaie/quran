"""وارسیِ نقل‌های method/ustad/ketabche.md: python3 scripts/ketabche.py
هر سطرِ  > "نقل" — `ویدئو [زمان]`  باید عیناً در گفتار باشد (check در ustadbuild)؛ تاریخِ سخن (نه انتشارِ کوتاه‌ویدئو) خودکار کنارش نوشته می‌شود."""
import json, re, sys
from pathlib import Path
sys.path.insert(0, 'scripts')
from ustadbuild import check
P = Path('method/ustad/ketabche.md')
Q = re.compile(r'^(\s*> "(.+)" — `([\w-]{11}) \[(\d+:\d\d:\d\d)\]`)(.*)$')
def main():
    D = {v['id']: v['date'] for v in map(json.loads, open('youtube/videos.jsonl'))}
    D |= {k: v['date'] for k, v in json.load(open('youtube/source.json')).items()}
    bad, out, n = [], [], 0
    for i, l in enumerate(P.read_text().split('\n'), 1):
        m = Q.match(l)
        if m:
            n += 1; d = D.get(m[3], '')
            if not d or not Path(f'youtube/merged/{m[3]}.txt').exists() or not check(m[3], m[4], m[2]): bad.append((i, m[3], m[4], m[2][:70]))
            l = f'{m[1]}، {d[:4]}-{d[4:6]}'
        elif l.lstrip().startswith('> "'): bad.append((i, 'قالب', l[:80]))
        out.append(l)
    if bad: print(*bad, sep='\n'); sys.exit(f'{len(bad)} خطا از {n}')
    P.write_text('\n'.join(out)); print('ok', n, 'نقل')
if __name__ == '__main__': main()
