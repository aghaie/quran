"""ابزار فقط‌قرآنی روی method/fix/quran.txt (مصحف ساده، بی‌اعراب). از ریشهٔ پروژه یا هر جای دیگر اجرا می‌شود.
  python3 scripts/qtool.py v 18:60-65         آیه‌ها
  python3 scripts/qtool.py w لحم              واژهٔ کامل با پیشوند/پسوند (و ف ب ل ك س ال … / ه هم كم نا …)؛ «الحمد» را نمی‌گیرد
  python3 scripts/qtool.py s لحم              زیررشته (رفتار قدیمِ w)
  python3 scripts/qtool.py r طير [-x أساطير]  ریشه: حروف به ترتیب، با حروف افزوده/عِلّه میانشان؛ اول صورت‌ها را با شمار چاپ می‌کند
  python3 scripts/qtool.py x "مجمع البحرين"   عبارت دقیق با مرزِ واژه، از روی نشانهٔ وقف (-s: زیررشته)
  python3 scripts/qtool.py p '^.ا.ل$'         regex روی واژه‌ها (فقط شمار صورت‌ها)
  python3 scripts/qtool.py c طير صافات        آیه‌هایی که همهٔ واژه‌ها را دارند (تطبیق مثل w)
  python3 scripts/qtool.py test               خودآزمایی
همزه و الف (أإآٱ→ا)، ى→ي، ة→ه، ؤ→و، ئ→ي در تطبیق یکسان می‌شوند؛ نمایش با متن اصلی است.
-x الگو: صورت‌های منطبق بر این regex کنار گذاشته می‌شوند (برای r، w، s)."""
import re, sys, collections
from pathlib import Path

BASM = 'بسم الله الرحمن الرحيم'
Q = {}
for l in open(Path(__file__).resolve().parent.parent / 'method/fix/quran.txt', encoding='utf-8'):
    s, a, t = l.rstrip('\n').split('|', 2); t = t.lstrip('﻿')
    if a == '1' and s != '1' and t.startswith(BASM): t = t[len(BASM):].lstrip()  # بسملهٔ آغازِ سوره جزءِ آیهٔ ۱ نیست؛ وگرنه شمارِ «الرحمن» و … باد می‌کند
    Q[(int(s), int(a))] = t

N = str.maketrans('أإآٱىةؤئ', 'اااايهوي')
def norm(x): return x.translate(N)
STOP = set('ۚۖۗ۞ۙۘ۩ۛۜ')
def words(t): return [x for x in t.split() if x not in STOP]
PRE = '(?:[وف]?(?:[بلكس]|ال|لل|بال|كال|وال|فال)?|ا)?'  # ponytail: پیشوندهای رایج؛ ترکیب‌های نادر از قلم می‌افتند — آن‌ها را با s یا p بجو
SUF = '(?:ه|ها|هم|هما|هن|ك|كم|كما|كن|نا|ي|ني|ا|ان|ين|ون|ات|وا|ت|تم|ن)?'

def word_re(w): return re.compile(f'^{PRE}{re.escape(norm(w))}{SUF}$')
def root_re(r):
    # ponytail: ریشه‌یابی تقریبی (حروف به ترتیب + افزوده/عله میان و پیرامون)؛ مثبت کاذب را با -x کنار بگذار، ریشه‌یاب واقعی اگر خطا زیاد شد
    gap, edge = '[اويت]?', '[اويتنمس]{0,3}'
    return re.compile('^' + PRE + edge + gap.join(re.escape(c) for c in norm(r).replace(' ', '')) + edge + SUF + '$')

def match(rx, excl=None):
    forms, ks = collections.Counter(), []
    for k, t in Q.items():
        hit = [x for x in words(t) if rx.search(norm(x)) and not (excl and re.search(excl, x))]
        if hit: ks.append(k); forms.update(hit)
    return ks, forms

def show(ks, forms=None):
    ks = list(ks); print(f'# {len(ks)} آیه')
    if forms: print('# صورت‌ها:', '، '.join(f'{f} {n}' for f, n in forms.most_common()))
    for k in ks: print(f'{k[0]}:{k[1]}  {Q[k]}')

def opt(a):
    excl = None
    if '-x' in a: i = a.index('-x'); excl = a[i + 1]; a = a[:i] + a[i + 2:]
    return a, excl

def test():
    ks, _ = match(word_re('لحم')); assert (56, 21) in ks and (1, 2) not in ks and len(ks) == 11, len(ks)
    ks, f = match(root_re('طير'), 'ساطير'); assert (76, 7) in ks and (12, 36) in ks and (3, 14) not in ks and 'الطير' in f, f
    ks, _ = match(word_re('صافات')); assert set(ks) == {(24, 41), (37, 1), (67, 19)}, ks
    assert norm('أإآى') == 'اااي'
    assert Q[(2, 1)] == 'الم' and len(match(word_re('الرحمن'))[0]) < 60, 'بسمله'
    import io, contextlib
    for ph, n in [('كمثل الذي', 2), ('الحمد لله', 23), ('يفسد فيها', 2), ('إني جاعل', 2)]:
        f = io.StringIO()
        with contextlib.redirect_stdout(f): main(['x', ph])
        assert f.getvalue().startswith(f'# {n} '), (ph, f.getvalue()[:20])
    print('ok')

def main(argv):
    m, *a = argv; a, excl = opt(a)
    if m == 'v':
        s, r = a[0].split(':'); lo, _, hi = r.partition('-')
        show(k for k in Q if k[0] == int(s) and int(lo) <= k[1] <= int(hi or lo))
    elif m == 'w': show(*match(word_re(a[0]), excl))
    elif m == 's': show(*match(re.compile(re.escape(norm(a[0]))), excl))
    elif m == 'r': show(*match(root_re(a[0]), excl))
    elif m == 'x':  # عبارتِ دقیق، با مرزِ واژه، بی‌اعتنا به نشانهٔ وقف میانِ واژه‌ها؛ -s = زیررشته (رفتارِ قدیم)
        if '-s' in a: a.remove('-s'); show(k for k, t in Q.items() if a[0] in t)
        else:
            rx = re.compile(r'(?<!\S)[وف]?[لبك]?' + r'\s+(?:[ۚۖۗ۞ۙۘ۩ۛۜ]\s+)*'.join(map(re.escape, a[0].split())) + r'(?:ه|ها|هم|هما|هن|ك|كم|كما|كن|نا|ي|ني)?(?!\S)')  # پیشوندِ واژهٔ اول و ضمیرِ پیوستهٔ واژهٔ آخر
            show(k for k, t in Q.items() if rx.search(t))
    elif m == 'p':
        c = collections.Counter(x for t in Q.values() for x in words(t) if re.search(a[0], x))
        print(sorted(c.items(), key=lambda i: -i[1])[:80])
    elif m == 'c':
        rs = [word_re(w) for w in a]
        show(k for k, t in Q.items() if all(any(r.search(norm(x)) for x in words(t)) for r in rs))
    elif m == 'test': test()

if __name__ == '__main__':
    main(sys.argv[1:])
