"""اصلاح‌های پس از ترجمهٔ انفال: verdicts.jsonl و rows-00N.txt هم‌زمان. python3 scripts/fix8.py [--dry]"""
import json, sys, glob
sys.path.insert(0, 'scripts'); import swords as S
P = 'method/mizan/verdicts.jsonl'
V = [json.loads(l) for l in open(P) if l.strip()]
ROWS = {f: open(f).read().split('\n') for f in glob.glob('method/mizan/rows-00[1-8].txt')}
log = []; T = 'جذبِ ۸'
def fix(dos, lem, sub, reading=None, rep=None, label=None, ev_add=(), ev_del=(), note=None, delete=False, retire=None):
    hit = [v for v in V if str(v['dossier']) == dos and v['by'] == 'میزان' and v.get('scope') != 'کهنه' and S.nf(lem) in [S.nf(x) for x in v['lem']] and sub in v['reading']]
    assert len(hit) == 1, (dos, lem, sub, len(hit))
    v = hit[0]; old = v['reading']
    if delete: V.remove(v)
    elif retire: v['scope'] = 'کهنه'; v['note'] = (v.get('note') or '') + '؛ ' + retire
    else:
        if reading: v['reading'] = reading
        if rep: assert rep[0] in v['reading'], rep; v['reading'] = v['reading'].replace(rep[0], rep[1])
        if label: v['label'] = label
        v['evidence'] = [e for e in v['evidence'] if e not in ev_del] + [e for e in ev_add if e not in v['evidence']]
        if note: v['note'] = (v.get('note') or '') + '؛ ' + note
    n = 0
    for f, L in ROWS.items():
        for i, l in enumerate(L):
            if l is None: continue
            c = l.split(' | ')
            if len(c) == 8 and c[0] == dos and c[4].strip() == old.strip():
                n += 1
                if delete: L[i] = None
                elif retire: c[7] += '؛ کهنه: ' + retire; L[i] = ' | '.join(c)
                else: c[4], c[5], c[6] = v['reading'], v['label'], '، '.join(v['evidence']); c[7] = v.get('note') or c[7]; L[i] = ' | '.join(c)
    log.append((dos, lem, 'حذف' if delete else 'کهنه' if retire else 'اصلاح', n))

# --- جذب: سطرهای خاصی که وارسی‌ها گفتند باید دستی کهنه شود (supersede فقط عام را برمی‌دارد)
K = 'جایگزین با سطرِ r008'
fix('r002','بَيْت','در این بخش', retire=K+' (خاصِ «البيت» بی‌وصف، همهٔ قرآن)')
fix('r004','رَأَى','بما أراك الله', retire=K+' (ماضیِ ‹أرى› = نشان دادن، ۴ آیه)')
fix('r002','فِتْنَة','در جنگ، فتنه', retire=K+' (با ۲:۱۹۳ و ۸:۳۹)')
fix('fit','عَدُوّ','قیدِ ‹باید از او پرهیز کرد›', retire='آن قید دیگر در حکمِ عام نیست (r008)')
fix('r002','غَفُور','پایانِ آیه‌های رخصت', retire=K+'؛ ‹پوشاننده› آیه‌ای پشتش نبود')
fix('r002','صابِر','گروهِ کم برابرِ بسیار', retire='حکمِ عامِ r008 همان آیه‌ها را می‌پوشاند؛ ‹کم برابرِ بسیار› شمارِ خودِ آیه است')
fix('r002','رِيح','توان/شکوه', reading='خاص: «ريح يوسف» (12:94) = بو', ev_del=['8:46'], note='نیمهٔ ۸:۴۶ (‹توان/شکوه›) برداشته شد: آیه‌ای پشتش نبود؛ سطرِ خاصِ r008 (ناشناخته)')
# --- هم‌سنگ کردن با حکم‌های تازه
fix('r007','عَلِيم','وصفِ آدم', rep=('نه دانا به همه چیز','نه وصفِ الله'))
fix('r107','يُراءُ','دیده شدن نزدِ مردم', reading='نمایاندن: کاری را برای آنکه دیگران ببینند کردن', note='هم‌سنگ با رِئاء (r008): ‹نزدِ مردم› همان «الناس»ِ ۴:۱۴۲ است و در ۱۰۷:۶ نیست')
fix('r004','مُهاجِر','برای خدا', reading='کسی که خانه و دیارِ خود را رها کرده و رفته؛ با «إلى» به سوی کسی', note='هم‌سنگ با هاجَرَ (r008): ‹برای خدا› قیدِ آیه است («والمهاجرين في سبيل الله» ۲۴:۲۲)')
fix('r004','مُجاهِد','در راهِ خدا', reading='سخت‌کوشنده؛ در برابرِ «القاعدون»', note='هم‌سنگ با جاهَدَ (r008): «في سبيل الله بأموالهم وأنفسهم» واژه‌های خودِ ۴:۹۵ است')
fix('r002','أَفْسَدُ','سامانِ زمین', reading='تباه کردن؛ ضدِ اصلاح («ولا تفسدوا في الأرض بعد إصلاحها»)', note='هم‌سنگ با فَساد و مُفْسِد: ‹زمین› قیدِ آیه است')
fix('r002','فَسَدَتِ','نظمِ زمین', reading='تباه شدن و به هم ریختن («لفسدت الأرض»، «لفسدتا»)', note='هم‌سنگ با فَساد: ‹زمین یا آسمان‌ها› فاعلِ آیه است')
fix('r004','مُسْتَضْعَف','توانِ رهایی', reading='ناتوان‌گرفته و زیرِ دست', note='‹خود توانِ رهایی ندارد› همان «لا يستطيعون حيلة»ِ ۴:۹۸ بود و ۴:۹۷ نقضش می‌کند («ألم تكن أرض الله واسعة فتهاجروا فيها»)')
fix('r003','خَيْل','(اسب)', rep=(' (اسب)',''), note='نامِ فارسی برداشته شد: قرآن فقط جایگاه را می‌گوید (قراردادِ چیستیِ نامعلوم)')
# --- دو حکمِ جمله‌ای که «عام» ثبت شده بود
for dos, lem, sub in [('r002','آمَنَ','باید به دل درآید'), ('r002','دُنْيا','را قرآن خود وصف می‌کند')]:
    v = [x for x in V if str(x['dossier'])==dos and S.nf(lem) in [S.nf(y) for y in x['lem']] and sub in x['reading']][0]
    old = v['reading']; v['reading'] = 'خاص: ' + old; v['scope'] = 'خاص'; v['note'] = (v.get('note') or '') + '؛ عام ← خاص (جذبِ ۸): حکمِ جمله/ترکیب است، نه معنای واژه'
    for f, L in ROWS.items():
        for i, l in enumerate(L):
            c = l.split(' | ')
            if len(c)==8 and c[0]==dos and c[4].strip()==old.strip(): c[4]=v['reading']; c[7]=v['note']; L[i]=' | '.join(c)
    log.append((dos, lem, 'عام←خاص', 1))
# --- علامت‌گذاریِ سطرهای جایگزین‌شده در rows-00N
for v in V:
    if v.get('scope')=='کهنه' and (v.get('note') or '').endswith('جایگزین با r008'):
        for f, L in ROWS.items():
            for i, l in enumerate(L):
                c = l.split(' | ')
                if len(c)==8 and c[0]==str(v['dossier']) and c[4].strip()==v['reading'].strip() and 'کهنه' not in c[7]: c[7]+='؛ کهنه: جایگزین با r008'; L[i]=' | '.join(c)
if '--dry' not in sys.argv:
    open(P, 'w').write(''.join(json.dumps(v, ensure_ascii=False) + '\n' for v in V))
    for f, L in ROWS.items(): open(f, 'w').write('\n'.join(l for l in L if l is not None))
for x in log: print(*x)
print(len(V), 'حکم')
