"""نحوِ آیه از Quranic Treebank (CC BY 4.0، Mendeley rk96pn66m4)، با برچسبِ اعرابِ کلاسیک: چه کسی فاعل است، صفت/خبر به کدام واژه برمی‌گردد، حرف به چه متعلق است.
  python3 scripts/nahw.py 1:5          هر جملهٔ این آیه: واژه ← نقش ← سرِ آن
  python3 scripts/nahw.py 2:30 -e      با برچسبِ انگلیسی (Subj/Obj/…)
  python3 scripts/nahw.py 4:157 -a     کلِ جمله، حتی بخشی که در آیه‌های پیش/پس است (جمله گاه تا ۳۱ آیه کش می‌آید)
  python3 scripts/nahw.py r فاعل 76    شمارِ هر برچسب در سوره (یا همهٔ قرآن بی شماره)
  python3 scripts/nahw.py test
داده: method/ext/nahw.sqlite (ساخت: scripts/pishin.py import). شاهد است، نه داور: إعرابِ یک دستور است و جای اختلافِ نحویان را یک‌سو کرده.
توکنِ پنهان (فاعلِ مستتر و …) واژهٔ روساخت ندارد و «(پنهان)» چاپ می‌شود؛ متنش در برچسبِ گروه (VS/NS) میانِ پرانتز می‌آید.
"""
import sqlite3, sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
C = sqlite3.connect(R / 'method/ext/nahw.sqlite')
SEG = {}  # (s,a,w) → [(نوع, متن)]  نوع: PREFIX | STEM | SUFFIX
for l in open(R / 'method/fix/morphology.txt', encoding='utf-8'):
    if l[0] == '#': continue
    loc, form, _, tag = l.rstrip('\n').split('\t')
    s, a, w, _ = map(int, loc.split(':'))
    SEG.setdefault((s, a, w), []).append(('PREFIX' if 'PREF' in tag else 'SUFFIX' if 'SUFF' in tag else 'STEM', form))


def surface(s, a, w, seg, nth):
    # ponytail: توکنِ treebank با بخشِ QAC از روی نوع و ترتیب جفت می‌شود، نه شناسهٔ مشترک؛ اگر نیافت، کلِ واژه
    xs = [f for k, f in SEG.get((s, a, w), []) if k == seg]
    return xs[nth] if nth < len(xs) else ''.join(f for _, f in SEG.get((s, a, w), []))


def rows(s, a):
    sids = [x for (x,) in C.execute('SELECT DISTINCT sentence_id FROM syntax_tokens WHERE surah_number=? AND ayah_number=? ORDER BY 1', (s, a))]
    out = []
    for sid in sids:
        T = C.execute('''SELECT t.token_id, t.surah_number, t.ayah_number, t.word_position, t.segment, t.head_token_id, t.rel_label, t.rel_label_ar,
                         t.is_sentence_root, c.label, c.text FROM syntax_tokens t LEFT JOIN syntax_constituents c USING(sentence_id, token_id)
                         WHERE sentence_id=? ORDER BY t.surah_number, t.ayah_number, t.word_position, t.token_position, t.token_id''', (sid,)).fetchall()
        txt, seen = {}, {}
        for tid, ts, ta, w, seg, *_ in T:
            if w is None: txt[tid] = '(پنهان)'; continue
            k = (ts, ta, w, seg); n = seen.get(k, 0); seen[k] = n + 1
            txt[tid] = surface(ts, ta, w, seg, n)
        out.append((sid, [(txt[t[0]], f'{t[1]}:{t[2]}', t[6], t[7], txt.get(t[5], '—') if t[5] is not None else '—', t[8], t[9], t[10]) for t in T]))
    return out


def show(ref, en=False, whole=False):
    s, a = map(int, ref.split(':'))
    for sid, toks in rows(s, a):
        print(f'جملهٔ {sid}')
        for word, loc, rel, rel_ar, head, root, grp, gtxt in toks:
            if rel == 'NonRel' and not grp or (loc != ref and not whole): continue
            lab = 'ریشهٔ جمله' if root else (rel if en else rel_ar)
            g = f'   [{grp}: {gtxt}]' if grp else ''
            print(f'  {word:<14} {lab:<12} ← {head}{"" if loc == ref else "  (" + loc + ")"}{g}')


def count(label, sura=None):
    q = 'SELECT rel_label_ar, rel_label, COUNT(*) FROM syntax_tokens WHERE (rel_label_ar=? OR rel_label=?)' + (' AND surah_number=?' if sura else '') + ' GROUP BY 1, 2'
    for r in C.execute(q, (label, label) + ((int(sura),) if sura else ())): print(*r, sep='\t')


def test():
    t = rows(1, 5)[0][1]
    b = lambda x: ''.join(c for c in x if not '\u064b' <= c <= '\u0670')
    d = [(b(w), ar, b(h)) for w, _, _, ar, h, *_ in t]
    assert ('نعبد', 'root', '—') in d and ('إياك', 'مفعول به', 'نعبد') in d, d
    assert any(w == '(پنهان)' and ar == 'فاعل' for w, _, _, ar, *_ in t)
    assert sum(1 for _ in C.execute('SELECT 1 FROM syntax_tokens')) == 139376
    print('ok')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'test': test()
    elif a[0] == 'r': count(a[1], a[2] if len(a) > 2 else None)
    else: show(a[0], '-e' in a, '-a' in a)
