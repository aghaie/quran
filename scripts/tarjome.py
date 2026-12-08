"""۱۳ ترجمهٔ فارسی کنارِ هم (ستونِ «خوانشِ سنت»). سنت است، نه شاهد و نه داور.
  python3 scripts/tarjome.py 2:30            همه، از نزدیک به لفظ تا ادبی
  python3 scripts/tarjome.py 2:30 Fooladvand یکی (نام‌ها: Ayati Khorramdel Fooladvand Makarem Ansarian Gharaati Khorramshahi Mojtabavi Moezzi Sadeqi Safavi Elahi-Ghomshei Bahrampour)
  python3 scripts/tarjome.py w 'دانشمند'     آیه‌هایی که دست‌کم یک ترجمه این را دارد، با شمارِ ترجمه‌ها
  python3 scripts/tarjome.py f 2:30          فاصله، قافیه، شمارِ واژه و حرفِ آیه
داده: method/ext/tarjome.sqlite (ساخت: scripts/pishin.py import؛ پروانهٔ ترجمه‌ها روشن نیست: فقط ریپوی خصوصی).
"""
import sqlite3, sys
from pathlib import Path

C = sqlite3.connect(Path(__file__).resolve().parent.parent / 'method/ext/tarjome.sqlite')


def show(ref, who=None):
    s, a = map(int, ref.split(':'))
    q = '''SELECT t.translator, r.style, t.trans_literal FROM ext_translations t JOIN ext_translators r USING(translator)
           WHERE surah_number=? AND ayah_number=?''' + (' AND t.translator=?' if who else '') + ' ORDER BY r.priority'
    for n, st, tx in C.execute(q, (s, a) + ((who,) if who else ())): print(f'[{n} · {st}] {tx}\n')


def words(w):
    for s, a, n in C.execute('''SELECT surah_number, ayah_number, COUNT(*) FROM ext_translations WHERE trans_literal LIKE ?
                                GROUP BY 1, 2 ORDER BY 1, 2''', (f'%{w}%',)): print(f'{s}:{a}\t{n}')


def fasila(ref):
    s, a = map(int, ref.split(':'))
    print(*C.execute('SELECT * FROM ayah_stylometry WHERE surah_number=? AND ayah_number=?', (s, a)).fetchone(), sep='\t')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'w': words(a[1])
    elif a[0] == 'f': fasila(a[1])
    else: show(a[0], a[1] if len(a) > 1 else None)
