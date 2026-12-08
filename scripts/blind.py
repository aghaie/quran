#!/usr/bin/env python3
"""آزمونِ کور: ورودیِ خواننده برای یک واژه — همهٔ آیه‌هایش، واژهٔ هدف در ⟦ ⟧، بی هیچ معنا.

  blind.py list                  فهرستِ ۲۰ واژه با معیارِ PREREG (بازتولیدپذیر)
  blind.py verses <لِم>[،<لِم>…]  آیه‌ها از صرف (رسمِ عثمانی)
"""
import re, sys, collections, pathlib, unicodedata
ROOT = pathlib.Path(__file__).resolve().parent.parent
K = lambda s: unicodedata.normalize('NFC', s)  # ترتیبِ تشدید/حرکت در نامِ لِم یکسان نیست؛ sorted نه: رَبّ=بَرّ، رُوح=حُور

def load():
    words = collections.defaultdict(lambda: collections.defaultdict(str))
    lem = collections.defaultdict(set)  # کلیدِ لِم ← {(s,a,w)}
    for l in open(ROOT / 'method/fix/morphology.txt'):
        k, form, tag, feat = l.rstrip('\n').split('\t')
        s, a, w, _ = map(int, k.split(':'))
        words[(s, a)][w] += form
        m = re.search(r'LEM:([^|]+)', feat)
        if m and tag in ('N', 'V'): lem[K(m.group(1))].add((s, a, w))
    return words, lem

def wordlist(lem):
    """معیار: لِم‌های «فاصله: زیاد» در فهرستِ Codex، به ترتیبِ شمارِ آیه؛ ۲۰ تای نخست."""
    rows = []
    for l in open(ROOT / 'method/readings/trial/codex/loan/out.md'):
        c = [x.strip() for x in l.split('|')[1:-1]]
        if len(c) < 9 or c[6] != 'زیاد': continue
        ls = [x.strip() for x in c[0].split('،')]
        v = {(s, a) for x in ls for s, a, _ in lem[K(x)]}
        rows.append((len(v), c[0], c[4]))
    rows.sort(key=lambda r: (-r[0], r[1]))
    return rows[:20]

def verses(words, lem, ls):
    hit = collections.defaultdict(set)
    for x in ls:
        assert lem[K(x)], f'لِم یافت نشد: {x}'
        for s, a, w in lem[K(x)]: hit[(s, a)].add(w)
    out = []
    for k in sorted(hit):
        ws = words[k]
        out.append(f'{k[0]}:{k[1]}  ' + ' '.join(f'⟦{ws[w]}⟧' if w in hit[k] else ws[w] for w in sorted(ws)))
    return out

def test():
    words, lem = load()
    r = wordlist(lem)
    assert r[0][1] == 'رَبّ' and len(r) == 20 and r[-1][1] == 'فاحِشَة', r
    v = verses(words, lem, ['زَكاة'])
    assert len(v) == 32 and v[0].startswith('2:43') and '⟦' in v[0], v[0]
    assert K('رَبّ') != K('بَرّ') and len(verses(words, lem, ['رُوح'])) == 20

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] == 'test': test(); print('ok'); sys.exit()
    words, lem = load()
    if a[0] == 'list':
        for i, (n, l, trad) in enumerate(wordlist(lem), 1): print(f'{i}\t{n}\t{l}\t{trad}')
    elif a[0] == 'verses':
        print('\n'.join(verses(words, lem, [x.strip() for x in a[1].split('،')])))
