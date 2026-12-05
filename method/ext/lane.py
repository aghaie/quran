"""Lane's Lexicon (لسان‌العرب، تاج‌العروس، صحاح… به انگلیسی). منبعِ لغتِ کلاسیک: شاهد است، نه داور (P5).
  python3 method/ext/lane.py رود            همهٔ مدخل‌های ریشه
  python3 method/ext/lane.py رود راود       فقط مدخل‌هایی که این واژه در سرواژه دارند"""
import sqlite3, re, sys, os, html
db = sqlite3.connect(os.path.join(os.path.dirname(__file__), 'lexicon.sqlite'))
def text(x):
    x = re.sub(r'<[^>]+>', ' ', x); return re.sub(r'\s+', ' ', html.unescape(x)).strip()
def lookup(root, word=None, n=4000):
    # Lane همزهٔ آغاز را «ا» می‌نویسد (اسف) و همزهٔ میان و پایان را «أ» (سأل، حمأ)
    r = re.sub('^[أإآء]', 'ا', root); r = r[0] + re.sub('[ءإآ]', 'أ', r[1:])
    rows = []
    for k in dict.fromkeys((root, r)):
        rows = rows or db.execute('select word, xml from entry where root=? order by nodenum', (k,)).fetchall()
    return [(w, text(x)[:n]) for w, x in rows if not word or (w and word in w)]
if __name__ == '__main__':
    for w, t in lookup(*sys.argv[1:3]): print(f'## {w}\n{t}\n')
