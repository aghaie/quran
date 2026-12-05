#!/usr/bin/env python3
"""قرائت‌های یک آیه: شاهدِ صورتِ واژه، نه داور (پشتوانهٔ هر قرائت را خودِ منبع می‌گوید؛ شاذ ≠ متواتر).
  qiraat.py 12:23 [--full]
سه لایه:
  ۱. Corpus Coranicum: ۱۸٬۰۰۰ قرائت با نامِ قاری، به حرف‌نویسیِ لاتین؛ فقط واژه‌هایی که با قاهره فرق دارند
  ۲. معجم القراءات (موسوعة) و ۳. النشرِ ابن‌جزری (م ۸۳۳): متنِ عربی، از spa5k/tafsir_api
داده: method/ext/coranicum/ (tarballِ telota/corpus-coranicum-tei) و method/ext/qiraat/ (fetch.sh)."""
import json, os, re, sys, collections
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CC = R + '/method/ext/coranicum/data/'
BOOKS = (('معجم القراءات (موسوعه)', 'al-qira-at-al-mawsoo-ah-al-qur-aniyyah'), ('النشر، ابن‌جزری', 'al-nashr-li-ibn-al-jazari'))

def cairo_tr(s, a):
    x = open(CC + 'cairo_quran/cairoquran.xml', encoding='utf8').read()
    p = f'transcribed-w-{s:03d}-{a:03d}-'
    return {int(n): w.strip() for n, w in re.findall(re.escape(p) + r'(\d+)" type="word_cc">([^<]*)<', x)}

def variants(s, a):
    x = open(CC + 'quran_variants/allvariants.xml', encoding='utf8').read(); key = f'{s:03d}:{a:03d}:'; out = []
    for it in re.findall(r'<item xml:id="variant_\d+">(.*?)</item>', x, re.S):
        if key not in it: continue
        who = re.search(r'<persName[^>]*>([^<]*)', it)[1].strip()
        W = [(int(n.split(':')[2]), w.strip()) for n, w in re.findall(r'<w n="([\d:]+)">([^<]*)', it) if n.startswith(key)]
        out.append((who, W))
    return out

def norm(w): return re.sub(r'[\s\-ʾ]', '', w.lower())

def show(ref, full):
    s, a = map(int, ref.split(':')); C = cairo_tr(s, a)
    print(f'## {ref} — قاهره (حرف‌نویسیِ CC): ' + ' '.join(C[k] for k in sorted(C)))
    G = collections.defaultdict(list)
    for who, W in variants(s, a):
        d = tuple((n, w) for n, w in W if norm(w) != norm(C.get(n, '')))
        if d: G[d].append(who)
    print(f'\n### Corpus Coranicum: {len(G)} قرائتِ متفاوت')
    for d, who in sorted(G.items()): print('• ' + ' · '.join(f'{n}: {C.get(n, "?")} → {w}' for n, w in d) + f'   ({"، ".join(sorted(set(who)))})')
    for name, slug in BOOKS:
        p = f'{R}/method/ext/qiraat/{slug}.jsonl'
        if not os.path.exists(p): print(f'\n### {name}: داده نیست (method/ext/qiraat/fetch.sh {slug})'); continue
        t = next((json.loads(l)['text'] for l in open(p, encoding='utf8') if f'"s": {s}, "a": {a},' in l), '')
        t = re.sub(r'\n\s*\n+', '\n', t).strip()
        print(f'\n### {name}\n' + (t if full or len(t) < 1500 else t[:1500] + f'… (+{len(t)-1500}؛ --full)') if t else f'\n### {name}: چیزی برای این آیه ندارد')

if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if not a or not re.fullmatch(r'\d+:\d+', a[0]): sys.exit(__doc__)
    show(a[0], '--full' in sys.argv)
