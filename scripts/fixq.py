"""«…» غیرقرآنی ← ‹…› در یک فایلِ سطری (در جا). python3 fixq.py rows.txt"""
import re, sys
sys.path.insert(0, 'scripts')
import vcheck as V
Q = V.quran(); allq = ' | '.join(Q.values())
def quranic(q):
    if re.search('[یکگپچژ‌]', q) or len(V.AR.findall(q)) < 2: return False
    parts = [p.strip() for p in V.norm(re.sub(r'…|\.\.\.|·|/', '|', q)).split('|') if len(p.strip()) > 1]
    return bool(parts) and all(p in allq for p in parts)
p = sys.argv[1]; t = open(p).read(); n = 0
def f(m):
    global n
    if quranic(m.group(1)): return m.group(0)
    n += 1; return '‹' + m.group(1) + '›'
t = re.sub(r'«([^»]+)»', f, t); open(p, 'w').write(t); print(n, 'نقل ← ‹›')
assert quranic('إن الإنسان خلق هلوعا') and not quranic('پیمان')
