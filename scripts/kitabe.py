#!/usr/bin/env python3
"""کتیبه‌های صفائی (عربیِ شمالیِ کهن، حدود ۱ پ.م تا ۴ م؛ پیش از اسلام). شاهدِ بیرون از قرآن، نه داور.
منبع: Al-Manaser & Macdonald, The OCIANA Corpus of Safaitic Inscriptions, Preliminary Edition (2017), Zenodo 5604411, CC BY 4.0.
  kitabe.py <ریشهٔ عربی>        کتیبه‌هایی که واژه‌ای با این ریشه دارند (حرف‌ها پشتِ هم در یک واژه)
  kitabe.py mean <انگلیسی>      جست‌وجو در ترجمهٔ انگلیسیِ ویراستاران
  kitabe.py lex <ریشهٔ عربی>    مدخل‌های واژه‌نامهٔ DIANA (Al-Jallad 2026): معنا، شاهدِ کتیبه، هم‌ریشه‌ها
  kitabe.py test
ترجمه‌ها برداشتِ ویراستاران است و گاه با عربیِ کلاسیک ساخته شده؛ فقط حرف‌های کتیبه گواه است.
بیشترِ کتیبه‌ها نام و نسب‌اند؛ پس برخوردِ ریشه اغلب در نامِ خاص است، نه در واژهٔ معنادار.
واژه‌نامه: Al-Jallad, Dictionary of the Inscriptions of Ancient North Arabia I: Safaitic, v2026.2, OCIANA,
  doi:10.5281/zenodo.23847495، CC BY-NC-ND 4.0؛ نویسنده کاربردِ دستیارِ هوشِ مصنوعی را مجاز دانست (۱۴ آذر ۱۴۰۵). پخش نشود.
ساخت: نمایه از PDFِ متن‌شده (pdftotext -layout) یک بار در method/ext/kitabe/safaitic.tsv."""
import os, re, sys
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'method/ext/kitabe/')
IDX = D + 'safaitic.tsv'
# عربی ← حرف‌نویسیِ ANA (س = s¹، ش = s²؛ Macdonald)
AR = {'ا': 'ʾ', 'أ': 'ʾ', 'إ': 'ʾ', 'ء': 'ʾ', 'آ': 'ʾ', 'ب': 'b', 'ت': 't', 'ث': 'ṯ', 'ج': 'g', 'ح': 'ḥ', 'خ': 'ḫ', 'د': 'd',
      'ذ': 'ḏ', 'ر': 'r', 'ز': 'z', 'س': 's¹', 'ش': 's²', 'ص': 'ṣ', 'ض': 'ḍ', 'ط': 'ṭ', 'ظ': 'ẓ', 'ع': 'ʿ', 'غ': 'ġ', 'ف': 'f',
      'ق': 'q', 'ك': 'k', 'ل': 'l', 'م': 'm', 'ن': 'n', 'ه': 'h', 'و': 'w', 'ي': 'y', 'ى': 'y'}

def fix(s, tr):
    if tr: s = s.replace('C!', '-').replace('C', '-')
    s = s.replace('!', ' ').replace('&', ' ')
    s = s if tr else re.sub(r'(?<=[a-zāīūēḥṣṭẓḍġḫ])V(?=[A-Za-zāīūḤ])', '-', s)   # نشانه‌های قلمِ PDF
    return re.sub(r'\s+', ' ', s).strip()

def build():
    L = open(D + 'ociana-safaitic-2017.txt', encoding='utf8').read().split('\n')
    with open(IDX, 'w', encoding='utf8') as o:
        for i, l in enumerate(L):
            if not l.startswith('URL:'): continue
            oid = (re.search(r'OCIANA_(\d+)', l) or [0, '?'])[1]; nb, j = [], i + 1
            while j < len(L) and not L[j].startswith(('URL:', 'Provenance:')) and len(nb) < 8:
                s = L[j].strip()
                if s and s != '&' and not re.fullmatch(r'Corpus.*\d+&?', s): nb.append(s)
                j += 1
            if len(nb) >= 3: o.write(f'{oid}\t{fix(nb[0], 0)}\t{fix(nb[1], 1)}\t{fix(" ".join(nb[2:]), 0)}\n')

def rows():
    if not os.path.exists(IDX): build()
    for l in open(IDX, encoding='utf8'): yield l.rstrip('\n').split('\t')

DIANA = D + 'diana.txt'   # هر ستون جدا: pdftotext -f p -l p -x 0|297 -y 0 -W 298 -H 842 (method/ext/README.md)
ROOTLINE = re.compile(r'[ʾʿa-zḏḍġḥḫṣśṭṯẓ]{2,4}')

def lex_roots():
    """ریشه ← متنِ همهٔ مدخل‌هایش (سرِ ریشه سطری تنهاست، مانندِ «ḫwf»)."""
    R, cur = {}, None
    for l in open(DIANA, encoding='utf8').read().split('\n'):
        s = l.strip()
        if ROOTLINE.fullmatch(s): cur = s; R.setdefault(cur, []); continue
        if cur and not re.fullmatch(r'[ivxl]+|\d+|\f.*', s): R[cur].append(l)
    return {k: '\n'.join(v).strip() for k, v in R.items()}

def lex(root):
    t = tr(root).replace('s¹', 's').replace('s²', 'ś')   # DIANA: s¹ = s، s² = ś
    R = lex_roots(); keys = [t] + ([t.replace('w', 'y'), t.replace('y', 'w')] if re.search('[wy]', t) else [])
    return [(k, R[k]) for k in dict.fromkeys(keys) if k in R and R[k]], t

def tr(root): return ''.join(AR.get(c, '') for c in root)

def by_root(root):
    t = tr(root); rx = re.compile(r'(?:^|[\s-])\S*' + re.escape(t) + r'\S*')
    def name_only(s):   # ponytail: «l X bn Y» = نسب؛ برخورد فقط در جایگاهِ نام ← آخرِ فهرست. نامِ جاهای دیگر را نمی‌شناسد
        w = s.split(); return all(i <= 1 and w[0] == 'l' or i and w[i - 1] in ('bn', 'bnt', 'ʾl', 'ḏ') for i, x in enumerate(w) if t in x)
    R = [r for r in rows() if rx.search(r[2])]
    return sorted(R, key=lambda r: name_only(r[2])), t

def test():
    assert tr('سلم') == 's¹lm' and tr('شعر') == 's²ʿr'
    assert fix('l!ʾs¹lm!bn!Kmd!hC!frs¹', 1) == 'l ʾs¹lm bn Kmd h-frs¹' and fix('the&sheVcamel', 0) == 'the she-camel'
    assert any('h-frs¹' in r[2] for r in by_root('فرس')[0])
    if os.path.exists(DIANA):
        assert any('camel' in b for h, b in lex('عقل')[0]) and any('wild ass' in b for h, b in lex('عرد')[0])
        assert any('to fear' in b for h, b in lex('خوف')[0]) and not any('ʿql' in b[:20] for h, b in lex('قول')[0])
        assert lex('شعر')[1] == 'śʿr'
    print('ok')

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] == 'test': test()
    elif a[0] == 'build': build()
    elif a[0] == 'lex':
        R, t = lex(a[1]); print(f'{a[1]} ← {t}: ' + ('در DIANA (Al-Jallad 2026) ریشه‌ای نیست' if not R else 'DIANA (Al-Jallad 2026)'))
        for h, b in R: print(f'\n### {h}\n{b}')
    elif a[0] == 'mean':
        R = [r for r in rows() if re.search(r'\b' + re.escape(' '.join(a[1:])), r[3], re.I)]
        print(f'{len(R)} کتیبه'); [print(f'{r[1]} [OCIANA {r[0]}]\n   {r[2]}\n   {r[3]}') for r in R[:20]]
    else:
        R, t = by_root(a[0]); print(f'{a[0]} ← {t}: {len(R)} کتیبه (بیشترشان نامِ خاص‌اند)')
        for r in R[:20]: print(f'{r[1]} [OCIANA {r[0]}]\n   {r[2]}\n   {r[3]}')
        R[20:] and print(f'… +{len(R)-20}')
