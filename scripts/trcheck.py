"""وارسیِ ترجمه با واژه‌نامه: هر آیه‌ای که لِمِ «فقط ناشناخته» دارد، در سطرِ ترجمه‌اش باید «ناشناخته» یا صورتِ عربیِ واژه در «» بیاید.
  python3 scripts/trcheck.py <فایلِ ترجمه> <سوره>      سطرهای ترجمه: «> N متن» (N رقمِ فارسی یا لاتین)
  python3 scripts/trcheck.py test
خطا = آیه‌ای که لِمِ ناشناخته دارد و ترجمه‌اش نه «ناشناخته» دارد نه آن واژه را به عربی؛ یعنی احتمالاً معنای بیرونی گرفته.
ponytail: نگاشتِ واژهٔ فارسی به عربی ممکن نیست؛ فقط نشانه را می‌جوید، پس «ناشناخته»ِ یک واژهٔ دیگر در همان آیه خطا را می‌پوشاند."""
import re, sys
sys.path.insert(0, __import__('os').path.dirname(__file__)); import swords as S

FA = str.maketrans('۰۱۲۳۴۵۶۷۸۹', '0123456789')
N = str.maketrans('أإآٱىةؤئ', 'اااايهوي')
def b(x): return S.bare(x).translate(N)

def unknown_lemmas():
    bl, br = S.verdicts()
    return {l for l in S.LEM if (vs := S.has(l, bl, br)) and all(v['label'] == 'ناشناخته' for v in vs)}

def lines(text):
    T = {}
    for l in text.splitlines():
        m = re.match(r'\s*>\s*([0-9۰-۹]+)\s+(.*)', l)
        if not m: continue
        n, rest = int(m.group(1).translate(FA)), m.group(2)
        while True:  # سطرِ چندآیه‌ای: «… ۲ …، ۳ …» را به آیه‌ها بشکن
            nxt = str(n + 1).translate(str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹'))
            k = re.search(r'(?:^|[\s،.؛:»)\]])' + nxt + r'\s', rest)
            if not k: break
            T.setdefault(n, []).append(rest[:k.start()]); rest = rest[k.end():]; n += 1
        T.setdefault(n, []).append(rest)
    return {a: ' '.join(v) for a, v in T.items()}

def check(text, sura, U, warn=None):
    errs = []
    for a, line in lines(text).items():
        uk = [l for l in S.SV.get((sura, a), {}) if l in U]
        if not uk or 'ناشناخته' in line: continue
        quoted = b(' '.join(re.findall(r'«([^»]+)»', line)))
        miss = [l for l in uk if b(l)[:3] not in quoted]
        if miss:
            bare = b(' '.join(re.findall(r'[\u0621-\u064A\u0671]+', line)))
            soft = [l for l in miss if b(l)[:3] in bare]  # عربیِ بی‌گیومه: هشدار، چون معنای فارسیِ کنارش را نمی‌سنجد
            if len(soft) < len(miss): errs.append((a, [l for l in miss if l not in soft]))
            elif warn is not None: warn.append((a, soft))
    return errs

if __name__ == '__main__':
    if sys.argv[1:] == ['test']:
        U = {'بَقْل'}
        assert check('> ۶۱ سبزی‌اش', 2, U) == [(61, ['بَقْل'])]
        assert check('> ۶۱ «بقل»ش [ناشناخته]', 2, U) == []
        assert check('> ۶۰ هر چه', 2, U) == []
        assert check('> ۶۰ «بقل» [ناشناخته]، ۶۱ سبزی', 2, U) == [(61, ['بَقْل'])]
        print('ok'); sys.exit()
    U = unknown_lemmas()
    w = []; e = check(open(sys.argv[1]).read(), int(sys.argv[2]), U, w)
    for a, m in w: print(f'⚠ {sys.argv[2]}:{a} عربیِ بی‌گیومه و بی «ناشناخته» (معنای فارسیِ کنارش را ببین): {" ".join(m)}')
    for a, m in e: print(f'✗ {sys.argv[2]}:{a} لِمِ ناشناخته بی‌نشان: {" ".join(m)}')
    print(f'{len(e)} خطا'); sys.exit(1 if e else 0)
