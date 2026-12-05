"""ابزارِ پیدا کردنِ همهٔ جاهای یک الگو در کلِ قرآن (برای roles.tsv و spec-extra.tsv). در اسکریپتِ موقت:
  import sys; sys.path.insert(0, 'scripts'); from patterns import *
  show('بعد ما', [x for x in allw if has(*x, 'ما') and has(x[0], x[1], x[2] - 1, 'بَعْد')])
F = تکه‌های واژه (pos, feat)، form = صورتِ بی‌اعراب، has = این لِم را دارد، ctx = واژه‌های کنارش، allw = نشانیِ همهٔ واژه‌ها.
نقش‌های roles.tsv پیشاپیش روی W نشسته‌اند؛ پس جای اصلاح‌شده با برچسبِ تازه دیده می‌شود."""
import re,sys,json; sys.path.insert(0,'scripts')
import interlinear as I, swords as S
W={s:I.words(s) for s in range(1,115)}
role=I.ROLE
F=lambda s,b,w:[(p,S.nf(f)+'|') for _,p,f in W[s].get((b,w),[])]
form=lambda s,b,w:S.bare(''.join(x[0] for x in W[s].get((b,w),[])))
ctx=lambda s,b,w,a=3,z=4:' '.join(form(s,b,i) for i in range(max(1,w-a),w+z+1)).strip()
L=lambda k:f'LEM:{S.nf(k)}|'
has=lambda s,b,w,k:any(L(k) in f for _,f in F(s,b,w))
allw=[(s,b,w) for s in W for (b,w) in W[s]]
def show(t,xs,a=3,z=4): print(f'\n## {t} ({len(xs)})'); print(' ; '.join(f'{s}:{b}:{w} {ctx(s,b,w,a,z)}' for s,b,w in xs))
