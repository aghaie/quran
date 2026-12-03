"""جفت‌آیه‌های تقریباً یکسان (هم‌پوشانی واژه ≥۰٫۷، فرق ۱ تا ۳ واژه) در کلِ مصحف + نمونهٔ تصادفی با بذرِ ثابت. آزمونِ P12/P13 و ق۲ در mizan.md. اجرا از ریشهٔ پروژه: python3 scripts/doublets.py"""
import random, collections, json, sys
STOP=set('ۚۖۗ۞ۙۘ۩ۛۜ')
Q={}
for l in open('method/fix/quran.txt',encoding='utf-8'):
    s,a,t=l.rstrip('\n').split('|',2); Q[(int(s),int(a))]=[x for x in t.lstrip('﻿').split() if x not in STOP]
ks=list(Q); idx=collections.defaultdict(set)
for k in ks:
    for w in set(Q[k]): idx[w].add(k)
pairs=[]
for k in ks:
    a=Q[k]
    if len(a)<5: continue
    cand=collections.Counter()
    for w in set(a):
        if len(idx[w])<300:
            for j in idx[w]:
                if j>k: cand[j]+=1
    for j,c in cand.items():
        b=Q[j]
        if len(b)<5 or a==b: continue
        sa,sb=collections.Counter(a),collections.Counter(b)
        inter=sum((sa&sb).values()); uni=sum((sa|sb).values())
        if inter/uni>=0.7:
            da=list((sa-sb).elements()); db=list((sb-sa).elements())
            if 1<=len(da)+len(db)<=3: pairs.append((k,j,da,db))
print(len(pairs),'جفت', file=sys.stderr)
kind=collections.Counter('جانشینی' if p[2] and p[3] else 'افزوده/حذف' for p in pairs)
print(dict(kind), file=sys.stderr)
random.seed(1129)
samp=random.sample(pairs,24)
for k,j,da,db in samp:
    print(f'{k[0]}:{k[1]} | {j[0]}:{j[1]} | فقط در اول: {" ".join(da) or "—"} | فقط در دوم: {" ".join(db) or "—"}')
