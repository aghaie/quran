#!/usr/bin/env python3
"""رسمِ نسخه‌های خطیِ کهن (Corpus Coranicum، ۱۹۳ نسخهٔ واژه‌به‌واژه) در برابرِ رسمِ قاهره. شاهدِ املا، نه داور.
  rasm.py 12:30            هر واژهٔ آیه در هر نسخه که آن را دارد، با تاریخِ نسخه
  rasm.py 12:30 --diff     فقط واژه‌هایی که نسخه با قاهره فرق دارد
  rasm.py word <رسم>       جاهایی که نسخه‌ها این صورت را نوشته‌اند (رسمِ بی‌نقطه: ٮ ٯ ڡ ں ح…)
  rasm.py test
نشان‌ها: ‹−و› حرفی که قاهره دارد و نسخه ندارد؛ ? ناخوانا؛ ~ نامطمئن.
تاریخ‌ها برآوردِ خودِ Corpus Coranicum است (بیشتر ۷۵۰–۱۰۰۰ م)؛ فقط ۱۸ برگ ۶۵۰–۷۵۰.
ساخت: نمایه یک بار از XML ساخته و در method/ext/coranicum/index.tsv نگه داشته می‌شود."""
import glob, os, re, sys, collections
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'method/ext/coranicum/')
IDX = D + 'index.tsv'

def word(x):
    """یک <w> ← (صورتِ نسخه با نشان، صورتِ قاهره)"""
    ms, cairo = '', ''
    for m in re.finditer(r'<supplied reason="([^"]+)"[^>]*>([^<]*)</supplied>|<unclear>([^<]*)</unclear>|([^<]+)|<[^>]+>', x):
        if m[1]:
            cairo += m[2]; ms += f'‹−{m[2]}›' if m[1] == 'omitted-in-original' else '?' * len(m[2])
        elif m[3] is not None: cairo += m[3]; ms += m[3] + '~'
        elif m[4]: cairo += m[4]; ms += m[4]
    return re.sub(r'\s+', '', ms), re.sub(r'\s+', '', cairo)

DOTLESS = str.maketrans('بتثنيىئجخذزشضظغفقكةأإآٱؤںکٯڨےۍیڧڢ', 'ٮٮٮٮٮٮٮححدرسصطعڡڡكهااااوٮكڡڡٮٮٮڡڡ')
def skel(w):
    """رسمِ بی‌نقطه برای مقایسه: بی‌حرکت، بی‌الفِ کوچک، حرف‌های هم‌شکل یکی."""
    return re.sub(r'[\u064b-\u065f\u0670\u06d6-\u06ed\u0640\u200d\u0621\u0674]', '', w).translate(DOTLESS)   # همزه در رسمِ کهن نیست

def cairo_words():
    x = open(D + 'data/cairo_quran/cairoquran.xml', encoding='utf8').read()
    return {f'{int(a)}:{int(b)}:{int(c)}': w for a, b, c, w in re.findall(r'<w xml:id="w-(\d+)-(\d+)-(\d+)">([^<]+)</w>', x)}

def build():
    C = cairo_words()
    with open(IDX, 'w', encoding='utf8') as o:
        for p in sorted(glob.glob(D + 'data/quran_manuscripts/*.xml')):
            x = open(p, encoding='utf8').read()
            if '<w n=' not in x: continue
            title = re.search(r'<title>([^<]+)', x)[1].strip(); date = (re.search(r'<origDate>([^<]*)', x) or [0, '?'])[1]
            W = {}   # واژه‌ای که در پایانِ سطر شکسته شده دو <w> با یک شماره دارد: به هم بچسبان
            for m in re.finditer(r'<w n="(\d+)-(\d+)-(\d+)">(.*?)</w>', x, re.S):
                if m[1] != '000': k = f'{int(m[1])}:{int(m[2])}:{int(m[3])}'; W[k] = W.get(k, '') + word(m[4])[0]
            for k, ms in W.items():   # واژه‌ای که هیچ حرفِ خوانده‌ای ندارد (افتاده یا ناخوانا) شاهد نیست
                if re.sub('‹−[^›]*›|[~?]', '', ms) and k in C: o.write(f'{k}\t{ms}\t{C[k]}\t{date}\t{title}\n')

def rows():
    if not os.path.exists(IDX): build()
    for l in open(IDX, encoding='utf8'): yield l.rstrip('\n').split('\t')

def same(ms, cairo):
    """نسخه با قاهره در رسم یکی است؟ ‹−› و ~ کنار می‌روند؛ ? هر حرفی می‌تواند باشد."""
    m = skel(re.sub('‹−[^›]*›|~', '', ms))
    return re.fullmatch(''.join('.' if c == '?' else re.escape(c) for c in m), skel(cairo)) is not None

def verse(ref, diff):
    pre = ref + ':'; W = collections.defaultdict(list)
    for k, ms, cairo, date, title in rows():
        if k.startswith(pre): W[(int(k.split(':')[2]), cairo)].append((ms, date, title))
    if not W: return print('هیچ نسخهٔ بازنویسی‌شده‌ای این آیه را ندارد')
    for (n, cairo), L in sorted(W.items()):
        L = [r for r in L if not diff or not same(r[0], cairo)]
        if not L: continue
        print(f'\n{ref}:{n}  قاهره: {cairo} ({skel(cairo)})   {len(L)} نسخه')
        for ms, date, title in sorted(L, key=lambda r: r[1]): print(f'   {ms:<14} {date:<10} {title}')

def find(w):
    c = collections.Counter((k, ms, cairo) for k, ms, cairo, *_ in rows() if skel(re.sub('[~?]|‹−[^›]*›', '', ms)) == skel(w))
    for (k, ms, cairo), n in sorted(c.items(), key=lambda x: [int(y) for y in x[0][0].split(':')]): print(f'{k}\t{ms}\tقاهره: {cairo}\t×{n}' + ('' if same(ms, cairo) else '\t≠'))
    if not c: print('پیدا نشد (رسمِ بی‌نقطه بده: ٮ ٯ ڡ ں)')

def test():
    assert word('و<supplied reason="illigible" source="#c">ٯ</supplied>ل<supplied reason="omitted-in-original" source="#c">و</supplied>') == ('و?ل‹−و›', 'وٯلو')
    assert word('و<unclear>ٮ</unclear>') == ('وٮ~', 'وٮ')
    assert skel('وَقَالَ') == 'وڡال' and same('و?ل', 'وَقَالَ') is False and same('وڡال', 'وَقَالَ') and same('و?ال', 'وَقَالَ')
    assert any(k == '7:42:9' and m == 'وسعها' for k, m, c, *_ in rows())
    print('ok')

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] == 'test': test()
    elif a[0] == 'build': build()
    elif a[0] == 'word': find(a[1])
    else: verse(a[0], '--diff' in a)
