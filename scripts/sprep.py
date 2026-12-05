"""ورودی‌های گامِ ۱ برای یک سوره: python3 scripts/sprep.py <پوشهٔ فهرست‌ها> <سوره> → lexN-list-*.txt (بی‌حکم‌ها، مرتب بر ریشه، ۷ دسته) و dossiers-00N/revN-in-*.md (حکم‌دارها با حکم و تا ۶ آیهٔ سوره)."""
import sys; sys.path.insert(0,'scripts')
import swords as S
Q={}
for l in open('method/fix/quran.txt',encoding='utf-8'):
    s,a,t=l.rstrip('\n').split('|',2); Q[(int(s),int(a))]=t.lstrip('﻿')
by_lem,by_root=S.verdicts(); N=int(sys.argv[2])
have,rare=[],[]
for lem,t in S.SURA[N].items():
    (have if S.has(lem,by_lem,by_root) else rare).append(lem)
rare.sort(key=lambda l:(S.LEM[l]['root'],l)); have.sort(key=lambda l:(S.LEM[l]['root'],l))
k=7; sz=-(-len(rare)//k)
for i in range(k):
    open(f'{sys.argv[1]}/lex{N}-list-{i}.txt','w').write('\n'.join(f"{l} (ریشه {S.LEM[l]['root'] or '-'}؛ {len(S.LEM[l]['verses'])} آیه)" for l in rare[i*sz:(i+1)*sz])+'\n')
sz=-(-len(have)//3)
for i in range(3):
    out=[]
    for l in have[i*sz:(i+1)*sz]:
        e=S.LEM[l]; out.append(f"## {l} (ریشه {e['root'] or '-'}؛ {len(e['verses'])} آیه در کلِ قرآن)")
        for v in S.has(l,by_lem,by_root): out.append(f"- حکمِ موجود: {v['label']}: {v['reading']} — گواه {', '.join(v['evidence'])}")
        vs=sorted(x for x in e['verses'] if x[0]==N)
        for x in vs[:6]: out.append(f"  - {x[0]}:{x[1]} {Q[x]}")
        if len(vs)>6: out.append(f"  - … و {len(vs)-6} آیهٔ دیگر در سوره {N} (`python3 scripts/swords.py lem {l}`)")
        out.append('')
    open(f'method/mizan/dossiers-{N:03d}/rev{N}-in-{i}.md','w').write('\n'.join(out))
print(len(rare),len(have))
