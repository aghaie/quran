"""در سطرهای ترجمهٔ مرحلهٔ ۲ («> N …»)، هر «…»ِ عربی که عیناً در همان آیه نیست به ‹…› برمی‌گردد (قانونِ ۶ِ TR-BRIEF).
  python3 scripts/p2quotes.py [--dry] NNN…   (بی‌شماره: همهٔ p2/0NN ≥ ۲۱)
ponytail: «…»ِ تودرتو را دست نمی‌زند و چاپ می‌کند؛ دستی ببین."""
import re, sys, glob
FA = str.maketrans('۰۱۲۳۴۵۶۷۸۹', '0123456789')
Q = {}
for l in open('method/fix/quran.txt'):
    p = l.rstrip('\n').split('|', 2)
    if len(p) == 3: Q[(int(p[0]), int(p[1]))] = p[2]
def nb(t):
    t = re.sub(r'[ً-ٰٟۖ-ۭـ]', '', t)
    return re.sub(r'\s+', ' ', re.sub(r'[.،؛:!؟?]', '', t.translate(str.maketrans('أإآٱىةؤئ', 'اااايهوي')))).strip()
dry = '--dry' in sys.argv
ns = [a for a in sys.argv[1:] if a.isdigit()] or [d[-3:] for d in sorted(glob.glob('method/readings/p2/0[2-9][0-9]')) if int(d[-3:]) >= 21]
n = 0
for s in ns:
    for f in glob.glob(f'method/readings/p2/{s}/tr*.md'):
        L = open(f).read().split('\n'); ch = False
        for i, l in enumerate(L):
            m = re.match(r'(\s*>\s*([0-9۰-۹]+)\s+)(.*)', l)
            if not m: continue
            v = nb(Q.get((int(s), int(m[2].translate(FA))), ''))
            body = m[3]
            if re.search(r'«[^»]*«', body): print('تودرتو', s, m[2], f); continue
            def rep(q):
                global n
                if re.search(r'[پچژگکی]', q[1]) or not re.search(r'[\u0600-\u06FF]', q[1]): return q[0]  # گفت‌وگوی فارسی
                if nb(q[1]) and nb(q[1]) in v: return q[0]
                n += 1; return '‹' + q[1] + '›'
            nb2 = re.sub(r'«([^»]+)»', rep, body)
            if nb2 != body: L[i] = m[1] + nb2; ch = True
        if ch and not dry: open(f, 'w').write('\n'.join(L))
print(n, 'نقل به ‹›', '(dry)' if dry else '')
