"""واژه‌های غیرعربی (فارسی، سریانی، حبشی…) در قرآن — شاهد، نه داور.
  python3 scripts/ajami.py 18:30        مدخلِ جفری که این آیه را نام می‌برد + مدخلِ سیوطی اگر واژه داده شود
  python3 scripts/ajami.py إستبرق       مدخلِ سیوطی (المهذب) با این واژه
  python3 scripts/ajami.py test
منبع‌ها (method/ext/lugha/، در git نیست):
  jeffery.txt    Arthur Jeffery, The Foreign Vocabulary of the Qur'an (1938)، OCR از archive.org (foreignvocabular030753mbp).
                 انگلیسی خواناست؛ عربی و پهلوی در OCR خراب است، پس نمایه با شمارهٔ آیه است.
  badrei.jsonl   سرواژه‌های ترجمهٔ فارسیِ جفری (فریدون بدره‌ای، «واژه‌های دخیل در قرآن مجید»، توس)؛ badrei.pdf.
                 سرواژهٔ عربی، آوانویسی، معنای فارسی و ارجاع‌ها با دو خوانشِ چشمیِ کور (Sonnet و Opus).
                 شمارهٔ آیه همان چاپ‌شده است: بیشتر کوفی، گاهی فلوگل (۲:۹۶ ← ۲:۱۰۲) و چند غلطِ چاپی؛ bad = در کوفی نیامده.
                 badrei.txt متنِ کامل با OCRِ tesseract (فقط برای جست‌وجو؛ خطا دارد، اصل را در pdf ببین).
  muhadhdhab.txt سیوطی (م ۹۱۱)، المهذب فيما وقع في القرآن من المعرب (OpenITI، Shamela0026097).
                 نقلِ لغت‌شناس (جوالیقی، ثعالبی، ابن‌درید) شاهد است؛ روایتِ تفسیری (ابن‌عباس، عکرمه، ضحاک…) نیست.
"""
import re, sys, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'method/ext/lugha/')
ROM = {'i': 1, 'v': 5, 'x': 10, 'l': 50, 'c': 100}

def rom(s):
    s = s.replace('I', 'l').replace('1', 'l').lower()   # OCR: «Ixxvi» = lxxvi
    if not s or any(c not in ROM for c in s): return None
    v = 0
    for a, b in zip(s, s[1:] + ' '):
        v += -ROM[a] if b in ROM and ROM[b] > ROM[a] else ROM[a]
    return v if 1 <= v <= 114 else None

REFLINE = re.compile(r'^\s*[ivxlcIVXLC1]{1,8}\s*,\s*\d')
def refs(lines):
    out = []
    for seg in ' '.join(lines).split(';'):
        m = re.match(r'\s*([ivxlcIVXLC1]{1,8})\s*,\s*([\d,\s\-]+)', seg)
        if not m or not rom(m.group(1)): continue
        for a in re.findall(r'(\d+)(?:\s*-\s*(\d+))?', m.group(2)):
            x, y = int(a[0]), int(a[1] or a[0])
            out += [(rom(m.group(1)), k) for k in range(x, min(y, x + 40) + 1)]
    return out

def jeffery():
    """مدخل‌ها با آیه‌هایشان (شماره‌گذاریِ فلوگل، چند آیه با مصحفِ کوفی فرق دارد)."""
    L = open(D + 'jeffery.txt', encoding='utf8', errors='replace').read().split('\n')
    E = []
    for i, l in enumerate(L):
        m = re.search(r'\(([^()]{2,25})\)\.?$', l.strip())
        if not m or len(l.strip()) > 50 or not re.search('[A-Za-z]', m.group(1)): continue
        j = i + 1
        while j < len(L) and not L[j].strip(): j += 1
        rl = []
        while j < len(L) and REFLINE.match(L[j]) and len(rl) < 4: rl.append(L[j]); j += 1
        if rl and (vs := refs(rl)): E.append({'t': m.group(1), 'line': i + 1, 'refs': vs})
    for a, b in zip(E, E[1:] + [{'line': len(L) + 1}]):
        a['text'] = '\n'.join(x for x in L[a['line']:b['line'] - 1] if x.strip())
    return E

def jhits(v, tol=4):
    """مدخل‌هایی که آیه‌ای در همان سوره و ±tol دارند، نزدیک‌ترین اول."""
    h = []
    for e in jeffery():
        d = min((abs(a - v[1]) for s, a in e['refs'] if s == v[0]), default=99)
        if d <= tol: h.append((d, e))
    return [e for d, e in sorted(h, key=lambda x: x[0])]

def bare(s):
    s = re.sub('[ً-ْٰـ*]', '', s or '').replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ی', 'ي').replace('ک', 'ك')
    return re.sub(r'^ال', '', s.strip())

def badrei():
    import json
    return [json.loads(l) for l in open(D + 'badrei.jsonl', encoding='utf8')]

def bhits(v=None, w=None, tol=4):
    """مدخل‌های بدره‌ای: با آیه (±tol، چون شماره‌ها گاهی فلوگل‌اند) یا با واژه."""
    out = []
    B = badrei()
    if w:   # سرواژه یا لِمِ همان واژه؛ هم‌ریشه‌ها (كفر ← كافور) فقط اگر هیچ‌کدام نبود
        hit = [e for e in B if bare(w) in bare(e['ar']).split(' و ') + [bare(e['ar']), bare(e.get('lem'))]]
        if w != re.sub('[ً-ْٰ]', '', w):   # واژهٔ با اعراب: فقط همان صورت (مَلَك نه مَلِك)
            import badlink
            ex = [e for e in hit if badlink.vowel(w) in (badlink.vowel(e['ar']), badlink.vowel(e.get('lem')))]
            hit = ex or [dict(e, homo=True) for e in hit]
        out += [(0, e) for e in hit or [e for e in B if bare(w) == e.get('root')]]
    for e in B:
        if v:
            d = min((abs(int(r.split(':')[1].split('-')[0]) - v[1]) for r in e['refs'] if int(r.split(':')[0]) == v[0]), default=99)
            if d <= tol: out.append((d, e))
    return [e for d, e in sorted(out, key=lambda x: x[0])]

def bshow(e):
    return ("== [هم‌نویسه، نه همین واژه] " if e.get('homo') else '') + f"== بدره‌ای، ص {e['page']} (چاپی {e['page'] + 5})  {e['ar']} ({e['latin']}): {e.get('gloss', '')} / {e.get('refs_raw', '')}" + (f"  [در کوفی نیامد: {', '.join(e['bad'])}]" if e.get('bad') else '')

def muhadhdhab(w):
    T = open(D + 'muhadhdhab.txt', encoding='utf8').read()
    bare = lambda s: re.sub('[ً-ْٰـ]', '', s).replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا')
    out = []
    for blk in re.split(r'\n(?=# [()])', T):
        h = re.match(r'# [()]\s*([^()]+?)\s*[()]', blk)
        if h and bare(w) in bare(h.group(1)): out.append(blk.replace('~~', '').strip())
    return out

def main(a):
    if a == 'test':
        E = jeffery(); print(len(E), 'مدخلِ جفری')
        assert any(e['t'] == 'Istabraq' and (18, 30) in e['refs'] for e in E)
        assert muhadhdhab('سندس')
        B = badrei(); print(len(B), 'سرواژهٔ بدره‌ای')
        assert any('Istabraq' in e['latin'] for e in bhits(w='إستبرق')) and bhits(v=(18, 31))
        print('ok'); return
    m = re.fullmatch(r'(\d+):(\d+)', a)
    if m:
        v = (int(m.group(1)), int(m.group(2)))
        import badlink
        B = badrei(); bl = bhits(v=v)
        for e in bl:
            print(bshow(e))
            if (t := badlink.jtext(e, B)): print(f"== جفری (سطرِ {e['jline']}، پیوند با {e['jby']})\n{t[:2500]}\n")
        seen = {e.get('jline') for e in B}   # مدخلی که سرواژهٔ بدره‌ای دارد فقط از راهِ همان می‌آید
        for e in jhits(v):   # مدخل‌های جفری که سرواژهٔ بدره‌ای ندارند (نزدیکیِ آیه؛ شاید بی‌ربط)
            if any(x and abs(e['line'] - x) <= 3 for x in seen): continue
            print(f"== جفری، فقط با نزدیکیِ آیه ({e['t']}، سطرِ {e['line']}؛ {len(e['refs'])} آیه)\n{e['text'][:2500]}\n")
    else:
        import badlink
        B = badrei()
        for e in bhits(w=a):
            print(bshow(e))
            if (t := badlink.jtext(e, B)): print(f"== جفری (سطرِ {e['jline']}، پیوند با {e['jby']})\n{t[:2500]}\n")
        for b in muhadhdhab(a): print('== سیوطی، المهذب\n' + b[:1500] + '\n')

if __name__ == '__main__':
    for x in sys.argv[1:] or ['test']: main(x)
