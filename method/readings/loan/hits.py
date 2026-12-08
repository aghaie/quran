"""واژه‌های فارسیِ هم‌ریشهٔ گمراه‌کننده (تصمیمِ نگهبانِ پروژه ۱۵ آذر ۱۴۰۵، ../trial/codex/loan/REVIEW.md) ← فهرستِ کار برای agentها.
  python3 method/readings/loan/hits.py [N]  → loan/hits-K.tsv (N بخش، پیش‌فرض ۶) و شمار
هر سطر: گروه، سوره:آیه، واژه‌های فارسیِ یافته، متنِ عربی، ترجمهٔ کنونی (colorpage.verses)، حکمِ هر واژهٔ هم‌ریشه در همین آیه (interlinear)."""
import re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / 'scripts'))
import colorpage as C, interlinear as I

# واژهٔ فارسی ← ریشه‌های عربی؛ گروه: A جابه‌جایی، B آیینی، C پرشمار (بسته به بافت)
W = {'A': {'سجده': 'سجد', 'سجود': 'سجد', 'صاعقه': 'صعق', 'سحر': 'سحر', 'جادو': 'سحر', 'ساحر': 'سحر', 'جادوگر': 'سحر',
           'قرن': 'قرن', 'ساعت': 'سوع', 'ملت': 'ملل', 'امت': 'أمم', 'امی': 'أمم', 'امیان': 'أمم', 'فتنه': 'فتن', 'قسط': 'قسط',
           'فاحشه': 'فحش', 'تأویل': 'أول', 'تاویل': 'أول', 'اعراب': 'عرب', 'جاهلیت': 'جهل', 'عورت': 'عور', 'محراب': 'حرب',
           'قربانی': 'هدي', 'خلاق': 'خلق', 'مشتبه': 'شبه', 'مثابه': 'ثوب'},
     'B': {'نماز': 'صلو', 'رکوع': 'ركع', 'تسبیح': 'سبح', 'حج': 'حجج', 'زکات': 'زكو', 'روح': 'روح', 'جن': 'جنن', 'جنیان': 'جنن'},
     'C': {'کتاب': 'كتب', 'آیه': 'أيي', 'آیات': 'أيي', 'دین': 'دين', 'حکیم': 'حكم', 'حکمت': 'حكم'}}
SUF = r'(?:‌?(?:ها|های|ان|یان|ش|شان|ت|تان|م|مان|ی|ِ|ٔ|ی‌ای))*'


def found(t):
    t = re.sub(r'[\u064b-\u0652]', '', re.sub(r'«[^»]*»|‹[^›]*›|\[[^\]]*\]', ' ', t))  # تشدید و اعراب (امّی)
    return [(g, w) for g, ws in W.items() for w in ws if re.search(rf'(?<![؀-ۿ‌]){w}{SUF}(?![؀-ۿ])', t.replace('حجت', ''))]


def rows():
    V = I.load()
    for s in range(int(sys.argv[2]) if sys.argv[2:] else 1, 115):
        q, tr = C.quran(s), C.verses(s, 300)
        il = None
        for v, t in tr.items():
            f = found(t)
            if not f:
                continue
            il = il or I.surah(s, V)
            roots = {W[g][w] for g, w in f}
            gl = [f"{x['a']} = {x['n'] or x['g']} [{x['l']}]" for x in il.get(v, [])
                  if x['ev'] and x['ev'][1] and x['ev'][1].group()[5:] in roots]
            yield ''.join(sorted({g for g, _ in f})), f'{s}:{v}', '،'.join(w for _, w in f), q.get(v, ''), t, ' || '.join(gl)


if __name__ == '__main__':
    n = int(sys.argv[1]) if sys.argv[1:] else 6
    L = list(rows()); D = Path(__file__).parent
    size = -(-len(L) // n)
    for k in range(n):
        with open(D / f'hits-{k}.tsv', 'w', encoding='utf-8') as o:
            for r in L[k * size:(k + 1) * size]:
                o.write('\t'.join(x.replace('\t', ' ').replace('\n', ' ') for x in r) + '\n')
    import collections
    print(len(L), 'آیه', dict(collections.Counter(c for r in L for c in r[0])))
