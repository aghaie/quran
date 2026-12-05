"""فایلِ سوره از گفتارِ استاد: python3 scripts/ustadbuild.py 12 → method/ustad/012.md از 012.txt
هر نقل باید عیناً (بی‌اعتنا به فاصله) در youtube/merged/<id>.txt، حداکثر ۹۰ ثانیه دور از زمانِ نوشته‌شده باشد؛ وگرنه خطا و بی‌خروجی."""
import sys, re
from pathlib import Path
sys.path.insert(0, 'scripts')
from ustadwin import lines, sec, rows
FA = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')
def check(vid, t, q, near=90):
    w = re.sub(r'\s+', ' ', ' '.join(l[2] for l in lines(vid) if abs(l[0] - sec(t)) <= near))
    return re.sub(r'\s+', ' ', q) in w
def main(s):
    p = Path(f'method/ustad/{s:03d}'); date = {r['id']: r['date'] for r in rows(s)}; bad, O, seen, last = [], [], set(), 0
    for i, l in enumerate(open(f'{p}.txt'), 1):
        if l.startswith('#') or not l.strip(): continue
        f = [x.strip() for x in l.split(' | ')]
        if len(f) != 6: bad.append((i, 'ستون', len(f))); continue
        a, vid, t, r, q, n = f; a = int(a)
        if vid not in date: bad.append((i, 'ویدئو', vid)); continue
        if not check(vid, t, q): bad.append((i, f'{s}:{a}', vid, t, q[:70]))
        if a < last: bad.append((i, 'ترتیب'))
        if a != last: O.append(f'\n### {str(s).translate(FA)}:{str(a).translate(FA)}'); last = a
        seen.add(a); d = date[vid]
        O.append(f'- {r}\n  > "{q}" — `{vid} [{t}]`، {d[:4]}-{d[4:6]}' + ('' if n == '-' else f'\n  - پیشین یا یادداشت: {n}'))
    if bad: print(*bad, sep='\n'); sys.exit(f'{len(bad)} خطا')
    head = Path(f'{p}.head.md'); Path(f'{p}.md').write_text((head.read_text() if head.exists() else '') + '\n'.join(O) + '\n')
    print('ok', len(seen), 'آیه،', sum(x.startswith('- ') for x in O), 'خوانش')
if __name__ == '__main__':
    if sys.argv[1] == 'test':
        l = lines('Crk4HQh8oBY')[2]; assert check('Crk4HQh8oBY', l[1], l[2][:40]); assert not check('Crk4HQh8oBY', l[1], 'no such quote xyz'); print('ok')
    else: main(int(sys.argv[1]))
