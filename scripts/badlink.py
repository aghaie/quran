"""پیوندِ سرواژه‌های بدره‌ای (ترجمهٔ فارسیِ جفری) به (۱) لِم و ریشهٔ قرآنی و (۲) مدخلِ انگلیسیِ جفری.
  python3 scripts/badlink.py         بازسازیِ پیوندها در method/ext/lugha/badrei.jsonl و گزارشِ شمار
  python3 scripts/badlink.py test
لِم: در آیه‌های ارجاع (±۴ برای شماره‌گذاریِ فلوگل) واژه‌ای که اسکلتِ حروفش با سرواژه بخواند، از morphology.txt.
جفری: هم‌ترازیِ یکنوا (هر دو کتاب به یک ترتیبِ الفبایی‌اند) میانِ آوانویسیِ بدره‌ای و سطرهای سرعنوانِ jeffery.txt.
"""
import json, re, sys, os, unicodedata, difflib
from collections import Counter
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
D = R + '/method/ext/lugha/'
WEAK = set('اوىيیةءأإآؤئٱٰ')

def bare(s):
    s = unicodedata.normalize('NFC', s or '')
    s = re.sub('[ً-ْٰۡ-ۭ*ـ]', '', s)
    return s.replace('ی', 'ي').replace('ک', 'ك').replace('ٱ', 'ا').strip()

def skel(s):
    s = re.sub(r'^[اأ]ل(?=..)', '', bare(s).split(' و ')[0].split(' ')[0])
    return ''.join(c for c in s if c not in WEAK)

def subseq(k, w):
    it = iter(w); return all(c in it for c in k)

def morph():
    W = {}   # (s,a) -> [(form, lem, root)]
    cur = None
    for l in open(R + '/method/fix/morphology.txt', encoding='utf-8'):
        loc, form, pos, feat = l.rstrip('\n').split('\t')
        s, a, w, seg = map(int, loc.split(':'))
        key = (s, a, w)
        if key != cur: W.setdefault((s, a), []).append(['', None, None]); cur = key
        x = W[(s, a)][-1]; x[0] += form
        m, r = re.search(r'LEM:([^|]+)', feat), re.search(r'ROOT:([^|]+)', feat)
        if m and 'PREF' not in feat and 'SUFF' not in feat: x[1] = m.group(1); x[2] = r.group(1) if r else '-'
    return W

def flat(s):
    s = re.sub('[أإآٱءؤئ]', 'ا', bare(s).split(' و ')[0].split(' ')[0])
    s = re.sub(r'^ال(?=..)', '', s)
    return s.replace('ى', 'ي').replace('ة', 'ه').rstrip('ا') or s

def match(e, lem, form):
    """۳: لِم همان سرواژه؛ ۲: اسکلتِ لِم برابر؛ ۱: اسکلتِ سرواژه در صورتِ واژه."""
    h = e['ar']
    if flat(lem) == flat(h): return 3
    k = skel(h)
    if len(k) >= 2 and skel(lem) == k: return 2
    if len(k) >= 2 and subseq(k, skel(form)): return 1
    return 0

FIX = {'Āmana': ('آمَنَ', 'أمن'), 'Baraʾa': ('نَبْرَأَ', 'برأ'), 'Dirham': ('دَراهِم', 'درهم'), 'Munāfeqūn': ('مُنافِق', 'نفق'), 'Kaṭi’a': ('خَطِيئَة', 'خطأ')}   # ارجاعِ غلطِ چاپی یا بی‌ارجاع

def link_lemma(e, W, lems):
    if e['latin'] in FIX: return FIX[e['latin']]
    c = Counter()
    for r in e.get('refs', []):
        s, a = int(r.split(':')[0]), int(re.split('[:-]', r)[1])
        for d in (0, 1, -1, 2, -2, 3, -3, 4, -4):
            hit = {(lem, root): match(e, lem, f) for f, lem, root in W.get((s, a + d), []) if lem}
            hit = {k: v for k, v in hit.items() if v}
            if hit:
                best = max(hit.values())
                for k, v in hit.items():
                    if v == best: c[k] += v
                break
    if not c or max(c.values()) < 2 * max(1, len(e.get('refs', [])) // 3):   # «به‌دفعات در قرآن» یا پیوندِ سست: با خودِ لِم
        for x in lems:
            if flat(x[0]) == flat(e['ar']): c[x] += 100
    if not c: return (None, None)
    # هم‌امتیازها (لِم‌های یک ریشه در یک آیه): آن‌که اعرابش به سرواژه نزدیک‌تر است (صَلَّى نه صِلِيّ، كَفَرَ نه كُفْر)
    return max(c, key=lambda x: (c[x], difflib.SequenceMatcher(None, vowel(x[0]), vowel(e['ar'])).ratio()))

def vowel(s):
    s = unicodedata.normalize('NFC', s or '').replace('ی', 'ي').replace('ک', 'ك').replace('ٱ', 'ا')
    s = re.sub('[أإآ]', 'ا', s)
    return re.sub('[ًٌٍْ*ـ]', '', s.split(' و ')[0]).strip()

def jheads():
    L = open(D + 'jeffery.txt', encoding='utf8', errors='replace').read().split('\n')
    H = []
    for i, l in enumerate(L):
        m = re.search(r'\(([^()]{2,30})\)\.?$', l.strip())
        if m and len(l.strip()) <= 60 and re.search('[A-Za-z]', m.group(1)) and i > 2000 \
           and not re.search(r'\d|,|\bLA\b|cf\.|ed\.|MSS', m.group(1)):
            H.append((i + 1, m.group(1)))
    return L, H

key = lambda s: re.sub('[^a-z]', '', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower())

def align(B, H):
    """هم‌ترازیِ یکنوا با امتیازِ شباهتِ آوانویسی (DP)."""
    n, m = len(B), len(H)
    sim = [[difflib.SequenceMatcher(None, key(b['latin']), key(h[1])).ratio() for h in H] for b in B]
    S = [[0.0] * (m + 1) for _ in range(n + 1)]; P = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            opts = [(S[i - 1][j], 1), (S[i][j - 1], 2)]
            if sim[i - 1][j - 1] >= .5: opts.append((S[i - 1][j - 1] + sim[i - 1][j - 1], 3))
            S[i][j], P[i][j] = max(opts)
    i, j, M = n, m, {}
    # (پس از DP)
    while i and j:
        if P[i][j] == 3: M[i - 1] = (j - 1, sim[i - 1][j - 1]); i -= 1; j -= 1
        elif P[i][j] == 1: i -= 1
        else: j -= 1
    return M

def build():
    B = [json.loads(l) for l in open(D + 'badrei.jsonl', encoding='utf8')]
    W = morph()
    lems = {(lem, root) for v in W.values() for f, lem, root in v if lem}
    for e in B:
        e['lem'], e['root'] = link_lemma(e, W, lems)
    L, H = jheads()
    M = align(B, H)
    for i, e in enumerate(B):
        for k in ('jline', 'jt', 'jsim', 'jby', 'jreject'): e.pop(k, None)
        if i in M:
            j, s = M[i]; e['jline'] = H[j][0]; e['jt'] = H[j][1]; e['jsim'] = round(s, 2); e['jby'] = 'نام'
    # سرعنوانی که OCR انداخته: بلوکِ ارجاعِ جفری (فلوگل) میانِ دو همسایهٔ پیوندخورده که با ارجاع‌های بدره‌ای بخواند
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ajami
    blocks = []
    for i, l in enumerate(L):
        if ajami.REFLINE.match(l) and not ajami.REFLINE.match(L[i - 1]) and not L[i - 1].strip().endswith(';'):
            rl, j = [], i
            while j < len(L) and ajami.REFLINE.match(L[j]) and len(rl) < 4: rl.append(L[j]); j += 1
            if (vs := ajami.refs(rl)): blocks.append((i + 1, vs))
    def jrefs(ln):   # ارجاع‌های جفری درست پس از سرعنوان
        for k in range(ln, min(ln + 8, len(L))):
            if ajami.REFLINE.match(L[k]):
                rl = []
                while k < len(L) and ajami.REFLINE.match(L[k]) and len(rl) < 4: rl.append(L[k]); k += 1
                return ajami.refs(rl)
        return []
    def overlap(e, vs):
        br = [(int(r.split(':')[0]), int(re.split('[:-]', r)[1])) for r in e.get('refs', [])]
        return sum(any(s == t and abs(a - b) <= 6 for t, b in vs) for s, a in br)
    for e in B:   # پیوندِ نامی که ارجاعش نمی‌خواند رد می‌شود
        if e.get('jby') == 'نام' and e.get('jsim', 1) < .85 and e.get('refs') and (vs := jrefs(e['jline'])) and not overlap(e, vs):
            e['jreject'] = e.pop('jt'); e.pop('jline'); e.pop('jsim'); e.pop('jby')
    for i, e in enumerate(B):
        if e.get('jline') or not e.get('refs'): continue
        lo = max([x.get('jline', 0) for x in B[:i]] or [2000]); hi = min([x['jline'] for x in B[i + 1:] if x.get('jline')] or [len(L)])
        br = [(int(r.split(':')[0]), int(re.split('[:-]', r)[1])) for r in e['refs']]
        best = max(((sum(any(s == t and abs(a - b) <= 4 for t, b in vs) for s, a in br), ln) for ln, vs in blocks if lo < ln < hi), default=(0, 0))
        if best[0] >= max(1, len(br) // 2):
            ln = best[1]; k = ln - 1
            while k > ln - 6 and L[k - 1].strip() == '': k -= 1
            e['jline'] = k if k > ln - 6 and re.search(r'\(', L[k - 1]) else ln; e['jt'] = '(از ارجاع)'; e['jby'] = 'ارجاع'
    # یک مدخلِ جفری فقط از آنِ یک سرواژه: در برخورد، آن‌که ارجاعِ بیشتری می‌خواند
    for ln in {e['jline'] for e in B if e.get('jline')}:
        S = [e for e in B if e.get('jline') == ln]
        if len(S) > 1:
            S.sort(key=lambda e: (e.get('jby') == 'نام', overlap(e, jrefs(ln))), reverse=True)
            for e in S[1:]: e['jreject'] = e.pop('jt'); e.pop('jline'); e.pop('jsim', None); e.pop('jby')
    B.sort(key=lambda x: x['page'])
    with open(D + 'badrei.jsonl', 'w', encoding='utf8') as f:
        for e in B: f.write(json.dumps(e, ensure_ascii=False) + '\n')
    return B

def jtext(e, B=None):
    """متنِ مدخلِ انگلیسیِ جفری برای این سرواژه (تا سرعنوانِ بعدی)."""
    if not e.get('jline'): return ''
    L = open(D + 'jeffery.txt', encoding='utf8', errors='replace').read().split('\n')
    nxt = min([x['jline'] for x in (B or []) if x.get('jline', 0) > e['jline']] or [e['jline'] + 80])
    return '\n'.join(x for x in L[e['jline'] - 1:nxt - 1] if x.strip())

if __name__ == '__main__':
    B = build()
    if sys.argv[1:] == ['test']:
        g = {e['latin']: e for e in B}
        f = lambda t: next(e for e in B if t in e['latin'])
        assert f('Istabraq')['lem'] and 'Istabraq' in f('Istabraq')['jt']
        assert 'Barzakh' in f('Barzakh')['jt'] and f('Barzakh')['root'] == 'برزخ'
        print('ok'); sys.exit()
    print(len(B), 'سرواژه;', sum(1 for e in B if e['lem']), 'با لِم;', sum(1 for e in B if e.get('jline')), 'با مدخلِ جفری')
    for e in B:
        if not e['lem'] or not e.get('jline') or e.get('jsim', 1) < .7:
            print(f"  ص{e['page']} {e['ar']} ({e['latin']}) lem={e['lem']} root={e['root']} jeffery={e.get('jt')} {e.get('jsim','')}")
