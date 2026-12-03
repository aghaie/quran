import re, sys, glob
LAB = ['علم', 'ظن قوی', 'ظن', 'ظن ضعیف', 'ناشناخته', 'رد']
def nl(x):
    x = x.replace('ي', 'ی').replace('ك', 'ک').replace('(شمار)', '').strip()
    parts = [p.strip() for p in re.split(r'\s*[·/،؛+]\s*', x.replace('خوانش ', '')) if p.strip()]
    parts = [p for p in parts if p in LAB]
    return ' · '.join(dict.fromkeys(parts)) if parts else None
N = sys.argv[1]  # مثلاً 006
L = 'method/net/links.tsv'
old = {tuple(sorted(l.split('\t')[:2])) for l in open(L).read().splitlines()[1:]}
out, bad, dup = [], [], 0
for f in sorted(glob.glob(f'method/net/hunts-{N}/*.md')):
    for l in open(f):
        c = l.rstrip('\n').split('\t')
        if len(c) < 5 or not re.match(r'^\d+:\d+$', c[0]) or not re.match(r'^\d+:\d+', c[1]): continue
        lab = nl(c[4])
        if not lab: bad.append(l); continue
        k = tuple(sorted(c[:2]))
        if k in old: dup += 1; continue
        old.add(k); out.append('\t'.join([c[0], c[1], c[2], c[3], lab, 'r'+N]))
print(len(out), 'نو؛', dup, 'تکراری؛', len(bad), 'بدبرچسب'); [print('✗', b[:150]) for b in bad]
if '--write' in sys.argv: open(L, 'a').write(''.join(o + '\n' for o in out))
