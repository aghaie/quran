"""هر لِمِ list-NN سطری در rows-NN دارد؟  python3 method/mizan/lexsweep/cover.py NN"""
import sys, unicodedata
from pathlib import Path
D = Path(__file__).resolve().parent; n = sys.argv[1]; nf = lambda x: unicodedata.normalize('NFC', x.strip())
want = [nf(l.split(' (')[0]) for l in open(D / f'list-{n}.txt', encoding='utf-8') if l.strip() and not l.startswith(' ')]
got = {nf(l.split(' | ')[3]) for l in open(D / f'rows-{n}.txt', encoding='utf-8') if l.count(' | ') == 7}
miss = [w for w in want if w not in got]
print(f'{len(want)} لِم، {len(want) - len(miss)} پوشیده؛ جا مانده: {" ".join(miss) or "-"}')
