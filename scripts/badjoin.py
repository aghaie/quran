"""سرواژه‌های جفری/بدره‌ای در برابرِ حکم‌های میزان: کدام لِم ردیفِ «بیرون از قرآن» دارد و جفری را آورده.
  python3 scripts/badjoin.py           گزارش
  python3 scripts/badjoin.py list      فهرستِ کار (بی‌ردیف یا بی‌جفری) به ترتیبِ اولویت، قالبِ mklists
"""
import json, sys, os, re, unicodedata
from collections import defaultdict
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, R + '/scripts'); import badlink
B = [json.loads(l) for l in open(R + '/method/ext/lugha/badrei.jsonl', encoding='utf8')]
V = [json.loads(l) for l in open(R + '/method/mizan/verdicts.jsonl', encoding='utf8')]
byl = defaultdict(list)
for v in V:
    for l in v.get('lem') or []: byl[unicodedata.normalize('NFC', l)].append(v)   # لِمِ دقیق: أَب و أَبّ، فَلَك و فُلْك جدا
RANK = {'ناشناخته': 0, 'ظن ضعیف': 1, 'ظن': 2, 'ظن قوی': 3, 'علم': 4}

def row(e):
    vs = byl.get(unicodedata.normalize('NFC', e['lem'] or ''), [])
    ext = [v for v in vs if v['label'] == 'بیرون از قرآن' and v['by'] == 'میزان' and v.get('scope') != 'کهنه']
    own = [v for v in vs if v['by'] == 'میزان' and v['label'] in RANK and v.get('scope') == 'عام'] or \
          [v for v in vs if v['by'] == 'میزان' and v['label'] in RANK]
    lab = min((v['label'] for v in own), key=RANK.get, default='-')
    cites = any('جفری' in v['reading'] for v in ext)
    b = 'جفری‌دار' if cites else 'بی‌جفری' if ext else 'بی‌ردیف' if vs else 'بیرون از واژه‌نامه'
    return b, lab, ext

if __name__ == '__main__':
    out = defaultdict(list)
    for e in B:
        b, lab, ext = row(e); out[b].append((RANK.get(lab, 9), lab, e))
    if sys.argv[1:] == ['list']:
        for b in ('بی‌ردیف', 'بی‌جفری'):
            for r, lab, e in sorted(out[b], key=lambda x: x[0]):
                if not e.get('jline'): continue
                print(f"{b}\t{lab}\t{e['lem']}\t{e['root']}\t{e['ar']}\t{e['latin']}\t{','.join(e['refs'][:6])}")
        sys.exit()
    for b in ('جفری‌دار', 'بی‌جفری', 'بی‌ردیف', 'بیرون از واژه‌نامه'):
        L = out[b]
        print(f'{b}: {len(L)}', ' | '.join(f"{lab}:{sum(1 for x in L if x[1] == lab)}" for lab in RANK if any(x[1] == lab for x in L)))
        if b != 'بی‌جفری': print('   ', '، '.join(e['lem'] for _, _, e in L))
