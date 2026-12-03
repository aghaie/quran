"""وارسیِ قرائت: هر نقلِ عربیِ داخلِ «…» که به یک آیه ارجاع دارد، باید عیناً (بی‌اعراب) در آن آیه باشد.

  python3 scripts/vcheck.py method/readings/070.md
  python3 scripts/vcheck.py test

الگوی شناخته: «متنِ عربی» نزدیکِ یک ارجاعِ سوره:آیه (با رقمِ لاتین یا فارسی) در همان سطر.
نقلی که در هیچ آیهٔ ارجاع‌شدهٔ آن سطر نیست = خطا. نقلی که ارجاع ندارد ولی در کلِ قرآن هم نیست = هشدار.
"""
import re, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
DIAC = re.compile(r'[ؐ-ًؚ-ٰٟۖ-ۭـۚۖۗ۞ۙۘ۩ۛۜ*]')
FA = str.maketrans('۰۱۲۳۴۵۶۷۸۹', '0123456789')
AR = re.compile(r'[ء-ي]')
FA_WORDS = {'ناشناخته', 'استاد', 'تازه', 'شتاب', 'علم', 'ظن', 'رد'}


def norm(t):
    t = DIAC.sub('', t); t = re.sub('[أإآٱ]', 'ا', t).replace('ى', 'ي').replace('ة', 'ه')
    return re.sub(r'\s+', ' ', t).strip()


def quran():
    return {(int(s), int(a)): norm(t) for s, a, t in (l.rstrip('\n').split('|', 2) for l in open(R / 'method/fix/quran.txt'))}


def check(text, Q, sura=None):
    allq = ' | '.join(Q.values())
    own = ' | '.join(v for (s, a), v in Q.items() if s == sura) if sura else ''
    errs, warns = [], []
    for n, line in enumerate(text.splitlines(), 1):
        L = line.translate(FA)
        refs = set()
        for m in re.finditer(r'\b(\d{1,3}):(\d{1,3})(?:[–-](\d{1,3}))?\b', L):
            s, a = int(m.group(1)), int(m.group(2)); b = int(m.group(3) or a)
            refs |= {(s, x) for x in range(a, b + 1) if (s, x) in Q}
        for q in re.findall(r'«([^»]+)»', line):
            # فارسی یا یادداشت را رد کن: حروفِ ویژهٔ فارسی (ی ک گ پ چ ژ)، نیم‌فاصله، «=»، «(»
            if len(AR.findall(q)) < 4 or re.search('[یکگپچژ‌=(]', q): continue
            # کسرهٔ اضافهٔ فارسی (هدفِ، اصحابِ) یا واژهٔ فارسیِ بی‌حرفِ ویژه («ناشناخته»): نقلِ قرآنی نیست
            if re.search("\u0650(\\s|$)", q) or q.strip() in FA_WORDS: continue
            q2 = q.replace('**', '')
            if '/' in q2: continue   # «الف/ب» فهرستِ گزینه است، نه نقل
            nq = norm(re.sub(r'…|\.\.\.|·', '|', q2))
            parts = [p.strip() for p in nq.split('|') if len(p.strip()) > 2]
            if not parts: continue
            if refs:
                ctx = ' '.join(Q[r] for r in refs)
                bad = [p for p in parts if p not in ctx and p not in own]
                if bad and not all(p in allq for p in bad):
                    errs.append((n, q, sorted(refs)))
                elif bad:
                    warns.append((n, q, 'در آیه‌های ارجاع‌شدهٔ این سطر نیست، ولی جای دیگری در قرآن هست'))
            elif not all(p in allq or p in own for p in parts):
                warns.append((n, q, 'بی‌ارجاع و در قرآن یافت نشد (اگر عربیِ غیرقرآنی است، نادیده بگیر)'))
    return errs, warns


def test():
    Q = {(1, 1): norm('بسم الله الرحمن الرحيم'), (70, 19): norm('إن الإنسان خلق هلوعا')}
    e, w = check('۷۰:۱۹ «إن الإنسان خلق هلوعا»', Q); assert not e and not w, (e, w)
    e, w = check('۷۰:۱۹ «إن الإنسان خلق جزوعا»', Q); assert e, e
    e, w = check('70:19 «إن الإنسان… هلوعا»', Q); assert not e, e
    print('ok')


if __name__ == '__main__':
    if sys.argv[1:] == ['test']: test(); sys.exit()
    Q = quran()
    m = re.search(r'(\d+)\.md$', sys.argv[1])
    e, w = check(open(sys.argv[1]).read(), Q, int(m.group(1)) if m else None)
    for n, q, r in e: print(f'✗ سطر {n}: «{q}» در {r} نیست')
    for n, q, m in w: print(f'⚠ سطر {n}: «{q}» — {m}')
    print(f'{len(e)} خطا، {len(w)} هشدار'); sys.exit(1 if e else 0)
