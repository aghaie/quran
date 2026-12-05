#!/usr/bin/env python3
"""ریشهٔ عربی ← هم‌ریشه‌ها در سه واژه‌نامهٔ آزاد (شاهد، نه داور):
  سریانی: Payne Smith 1903 (OCR، معنای انگلیسی گاه خراب)
  آرامیِ تلمود و ترگوم: Jastrow 1903 (Sefaria)
  گعز: Dillmann 1865 (TraCES، CC BY-NC-SA؛ معنا لاتین)
تطبیقِ حرف‌ها با جدولِ هم‌آواییِ سامی است؛ چند گزینه برای ث ذ ض ظ غ خ س ش. برخوردِ صوری هم‌ریشگی را ثابت نمی‌کند.
  اکدی: Chicago Assyrian Dictionary (ISAC، آزاد؛ OCR، اسکلتِ هم‌خوان، حلقی‌ها می‌افتند)
  + پشیتا (کتاب‌مقدسِ سریانی، Mosul 1887–1891): کاربردِ ریشه در متن، نه در واژه‌نامه
کاربرد: python3 scripts/semitic.py كتب [--full]   (دریافتِ داده: method/ext/README.md)"""
import csv, glob, html, itertools, json, os, re, sys
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'method/ext/semitic/')
#        عربی: (سریانی, عبری/آرامی, گعز)
M = {'ا': ('ܐ', 'א', 'አ'), 'أ': ('ܐ', 'א', 'አ'), 'إ': ('ܐ', 'א', 'አ'), 'ء': ('ܐ', 'א', 'አ'), 'آ': ('ܐ', 'א', 'አ'),
     'ب': ('ܒ', 'ב', 'በ'), 'ت': ('ܬ', 'ת', 'ተ'), 'ث': ('ܬ', 'שת', 'ሰ'), 'ج': ('ܓ', 'ג', 'ገ'), 'ح': ('ܚ', 'ח', 'ሐ'),
     'خ': ('ܚ', 'ח', 'ኀ'), 'د': ('ܕ', 'ד', 'ደ'), 'ذ': ('ܕ', 'זד', 'ዘ'), 'ر': ('ܪ', 'ר', 'ረ'), 'ز': ('ܙ', 'ז', 'ዘ'),
     'س': ('ܣܫ', 'סש', 'ሰ'), 'ش': ('ܫ', 'ש', 'ሰሠ'), 'ص': ('ܨ', 'צ', 'ጸ'), 'ض': ('ܥ', 'צע', 'ፀ'), 'ط': ('ܛ', 'ט', 'ጠ'),
     'ظ': ('ܛ', 'צט', 'ጸ'), 'ع': ('ܥ', 'ע', 'ዐ'), 'غ': ('ܥ', 'ע', 'ዐ'), 'ف': ('ܦ', 'פ', 'ፈ'), 'ق': ('ܩ', 'ק', 'ቀ'),
     'ك': ('ܟ', 'כ', 'ከ'), 'ل': ('ܠ', 'ל', 'ለ'), 'م': ('ܡ', 'מ', 'መ'), 'ن': ('ܢ', 'נ', 'ነ'), 'ه': ('ܗ', 'ה', 'ሀ'),
     'و': ('ܘ', 'ו', 'ወ'), 'ي': ('ܝ', 'י', 'የ'), 'ى': ('ܝ', 'י', 'የ')}
GEZ_EQ = {'ሐ': 'ሀኀ', 'ኀ': 'ሀሐ', 'ሀ': 'ሐኀ', 'ሰ': 'ሠ', 'ሠ': 'ሰ', 'ጸ': 'ፀ', 'ፀ': 'ጸ', 'አ': 'ዐ', 'ዐ': 'አ'}  # در نسخه‌های گعز جابه‌جا نوشته می‌شوند
HEB_FINAL = str.maketrans('ךםןףץ', 'כמנפצ')
def keys(root, i, eq={}):
    opts = [M[c][i] + ''.join(eq.get(x, '') for x in M[c][i]) for c in root if c in M]
    if root[-1:] in 'ويى': opts[-1] += ('ܐ', 'הא', 'የወ')[i]   # ناقص: زكو ← ܙܟܐ، זכה
    return {''.join(p) for p in itertools.product(*opts)}
def strip(s, rx): return re.sub(rx, '', s)
def gez_base(s): return ''.join(chr(0x1200 + (ord(c) - 0x1200) // 8 * 8) if 0x1200 <= ord(c) < 0x1380 else '' for c in s)
def cut(t, full): t = re.sub(r'\s+', ' ', t).strip(); return t if full else t[:300] + ('…' if len(t) > 300 else '')

def syriac(root, full):
    K = keys(root, 0); out = []
    with open(D + 'payne-smith-1903.tsv', encoding='utf8') as f:
        for r in csv.DictReader((l for l in f if not l.startswith('#')), delimiter='\t'):
            if r['consonantal_key'] in K: out.append(f"{r['lemma']} ({r['pos'] or '-'}, ص {r['page']}): {cut(r['definition'], full)}")
    return out

def jastrow(root, full):
    K = keys(root, 1); hw = json.load(open(D + 'jastrow/hw.json', encoding='utf8')); out = []
    for i, col, h, gloss, disp in hw:
        if any(strip(w, r'[^א-ת]', ).translate(HEB_FINAL) in K for w in re.split(r'[|,\s]+', h)):
            out.append(f"{disp} [{i}, ستون {col}]: {cut(gloss, full)}")
    return out

def dillmann(root, full):
    K = keys(root, 2, GEZ_EQ); out = []
    for p in glob.glob(D + 'dillmann/**/*.xml', recursive=True):
        x = open(p, encoding='utf8').read(); m = re.search(r'<form[^>]*>.*?<foreign[^>]*>([^<]+)', x, re.S) or re.search(r'<title>([^<]+)', x)
        if not m or gez_base(m[1]) not in K: continue
        body = x[x.find('<text'):] if '<text' in x else x
        out.append(f"{m[1].strip()} [{os.path.basename(p)}]: {cut(html.unescape(re.sub(r'<[^>]+>', ' ', body)), full)}")
    return out

# عربی ← اکدی پس از OCRِ CAD (š ṣ ṭ ḫ به s t h ساده شده‌اند). اکدی ح ع ه ء و ي را بیشتر از دست داده: '' یعنی می‌افتد
AKK = {'ب': 'b', 'ت': 't', 'ث': 's', 'ج': 'g', 'ح': '', 'خ': 'h', 'د': 'd', 'ذ': 'z', 'ر': 'r', 'ز': 'z', 'س': 's', 'ش': 's',
       'ص': 's', 'ض': 's', 'ط': 't', 'ظ': 's', 'ع': '', 'غ': 'h', 'ف': 'p', 'ق': 'q', 'ك': 'k', 'ل': 'l', 'م': 'm', 'ن': 'n',
       'ه': '', 'و': '', 'ي': '', 'ى': '', 'ء': '', 'ا': '', 'أ': '', 'إ': '', 'آ': ''}
CAD_HW = re.compile(r"(?:^|\s{3,})([a-zšṣṭḫāēīūâêîû][a-zāēīūâêîûšṣṭḫ'\-]{1,24})\b[^;\n]{0,45}?\s(s|v|adj|adv|prep|conj|interj|pron|num)\.\s?[;,]", re.M)
def akk_skel(w):
    w = w.translate(str.maketrans('šṣṭḫāēīūâêîû', 'stheaeiuaeiu'))
    return re.sub(r"[aeiouwyj'\-]", '', re.sub(r'(.)\1', r'\1', w))
def cad(root, n=12):
    """مدخل‌های واژه‌نامهٔ آشوریِ شیکاگو (CAD، ISAC، آزاد) با همان اسکلتِ هم‌خوان.
    ponytail: OCRِ دوستونی و افتادنِ حروفِ حلقی ← هم جا می‌اندازد هم بی‌ربط می‌آورد؛ برای ریشه‌ای که حلقی دارد اسکلت کوتاه و پرخطاست."""
    k = re.sub(r'(.)\1', r'\1', ''.join(AKK.get(c, '') for c in root))
    if len(k) < 2: return k, ['اسکلتِ اکدی کمتر از دو هم‌خوان دارد؛ جست‌وجو بی‌معناست']
    out = []
    for f in sorted(glob.glob(D + 'cad/cad_*.txt')):
        L = open(f, encoding='utf8').read().split('\n')
        for i, l in enumerate(L):
            for m in CAD_HW.finditer(l):
                if akk_skel(m[1]) == k: out.append(f"{m[1]} [{os.path.basename(f)}:{i+1}]: {l[m.start(1):m.start(1)+130].strip()}")
    return k, out

SYR_MARK = re.compile(r'[\u0730-\u074a\u0303\u0304\u0307\u0308\u0331\u0330\u0323\u0325\u0711]')
def peshitta(root, n=8):
    """آیه‌های پشیتا (Mosul 1887–1891، OCR، مالکیتِ عمومی) که واژه‌ای با این ریشه دارند: حرف‌ها پشتِ هم، با پیشوند/پسوند.
    ponytail: الگوی تقریبی؛ ریشهٔ دوحرفیِ پنهان در واژهٔ دیگر هم برخورد می‌دهد."""
    K = keys(root, 0); rx = re.compile('|'.join(sorted(K, key=len, reverse=True)))
    hit, tot = [], 0
    for f in sorted(glob.glob(D + 'peshitta/*.tsv')):
        for l in open(f, encoding='utf8'):
            if l.startswith('#') or '\t' not in l: continue
            ref, txt = l.split('\t')[:2]; bare = SYR_MARK.sub('', txt)
            ws = [w for w in bare.split() if rx.search(w) and len(w) <= len(root) + 4]
            if ws: tot += 1; len(hit) < n and hit.append(f'{ref}: {txt.strip()}  ‹{" ".join(ws)}›')
    return tot, hit

if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; full = '--full' in sys.argv
    if not a: sys.exit(__doc__)
    root = strip(a[0], r'[ً-ْٰ\s]')
    k, c = cad(root); print(f'\n## اکدی — CAD (اسکلت: {k}): {len(c)}'); print('\n'.join('• ' + x for x in c[:12]) or 'نیست')
    tot, h = peshitta(root); print(f'\n## پشیتا (کتاب‌مقدسِ سریانی): {tot} آیه'); print('\n'.join('• ' + x for x in h) or 'نیست')
    for name, fn in (('سریانی — Payne Smith 1903', syriac), ('آرامی — Jastrow 1903', jastrow), ('گعز — Dillmann 1865', dillmann)):
        r = fn(root, full); print(f'\n## {name}: {len(r)}'); print('\n'.join('• ' + x for x in r[:15]) or 'برخوردی نیست'); r[15:] and print(f'… +{len(r)-15}')
