"""ترجمهٔ واژه‌به‌واژهٔ رنگی از واژه‌نامهٔ سنجیده؛ بی هیچ مدلِ زبانی.
python3 scripts/interlinear.py 80            → چاپِ آزمایشی
python3 scripts/interlinear.py --json 80 81  → داده برای colorpage (فهرستِ آیه‌ها، هر آیه فهرستِ واژه‌ها)
معنای هر واژهٔ ریشه‌دار: حکمِ خاصی که این آیه را در گواهش دارد، وگرنه بالاترین حکمِ عام (verdicts.jsonl)؛ بی‌حکم = خاکستری.
حرف‌ها و ضمیرها از جدولِ کوچکِ دستوریِ پایین معنا می‌گیرند (بی‌رنگ؛ معنای دستوری، نه داوریِ میزان).
"""
import collections, hashlib, json, re, sys
sys.path.insert(0, 'scripts')
import swords as S

RANK = {'علم': 4, 'ظن قوی': 3, 'ظن': 2, 'ظن ضعیف': 1, 'ناشناخته': 0}
CODE = {'علم': 'ilm', 'ظن قوی': 'qavi', 'ظن': 'zann', 'ظن ضعیف': 'zaif', 'ناشناخته': 'unk'}
# ponytail: جدولِ دستوری فقط پرکاربردهاست؛ حرفِ نیامده با خودِ لِمِ عربی نشان داده می‌شود
PART = {'و': 'و', 'ف': 'پس', 'ب': 'با/به', 'ل': 'برای', 'ك': 'مانندِ', 'س': 'خواهد', 'مِن': 'از', 'فِي': 'در', 'عَلَى': 'بر',
        'إِلَى': 'به سوی', 'عَن': 'از', 'ما': 'آنچه/نه', 'لا': 'نه', 'إِنّ': 'همانا', 'الَّذِي': 'که', 'ذا': 'این', 'مَن': 'هر که',
        'إِن': 'اگر', 'إِلّا': 'جز', 'أَن': 'که', 'أ': 'آیا', 'إِذا': 'هرگاه', 'قَد': 'به‌راستی', 'أَنّ': 'که', 'ي': 'ای', 'يا': 'ای',
        'لَم': 'نـ (گذشته)', 'ثُمّ': 'سپس', 'إِذ': 'آنگاه که', 'أَو': 'یا', 'لَو': 'اگر', 'لَمّا': 'چون', 'مَع': 'با', 'حَتَّى': 'تا',
        'أَم': 'یا', 'لَعَلّ': 'باشد که', 'بَل': 'بلکه', 'لَن': 'هرگز نـ', 'هَل': 'آیا', 'لَوْلا': 'چرا نه / اگر نبود', 'ه': 'ها',
        'إِنَّما': 'تنها', 'كُلّ': 'هر', 'بَيْن': 'میانِ', 'عِند': 'نزدِ', 'كَيْف': 'چگونه', 'أَيّ': 'کدام', 'هُنا': 'این‌جا', 'ن': 'ـا',
        'كَلّا': 'نه چنین', 'أَمّا': 'اما', 'بَلَى': 'آری', 'كَأَنّ': 'گویی', 'لٰكِن': 'ولی', 'لٰكِنّ': 'ولی', 'غَيْر': 'جز',
        'سَوْف': 'خواهد', 'أَلا': 'هان', 'إِذًا': 'آنگاه', 'أَنَّى': 'چگونه/از کجا', 'ماذا': 'چه چیز', 'لَدَى': 'نزدِ', 'كَم': 'چه بسیار',
        'أَيْن': 'کجا', 'لَيْت': 'کاش', 'كَي': 'تا', 'مَتَى': 'کی', 'هُنالِك': 'آنجا', 'كَأَنْ': 'گویی', 'كَأَيِّن': 'چه بسیار', 'أَيّان': 'کی',
        'ثَمّ': 'آنجا', 'نَعَم': 'آری', 'مَهْما': 'هرچه', 'إِي': 'آری', 'ت': 'سوگند به', 'ذُو': 'دارای'}
# همان حرف با نقشِ دیگر (برچسبِ نخستِ QAC). رشتهٔ تهی = در فارسی چیزی نمی‌افزاید
TAG = {('ل', 'EMPH'): 'همانا', ('ل', 'PRP'): 'تا', ('ل', 'IMPV'): 'باید', ('ل', 'DIST'): '', ('ن', 'EMPH'): '', ('ه', 'ATT'): '',
       ('ما', 'REL'): 'آنچه', ('ما', 'NEG'): 'نه', ('ما', 'PREV'): '', ('ما', 'SUP'): '', ('ما', 'INTG'): 'چه', ('ما', 'SUB'): 'آنچه', ('ما', 'COND'): 'هرچه',
       ('لا', 'PRO'): 'نباید', ('مَن', 'REL'): 'کسی که', ('مَن', 'INTG'): 'چه کسی', ('إِن', 'NEG'): 'نه', ('إِن', 'CERT'): 'همانا',
       ('إِذا', 'SUR'): 'ناگهان', ('لَمّا', 'NEG'): 'هنوز نـ', ('لَمّا', 'EXP'): 'جز', ('لَوْلا', 'EXH'): 'چرا نه', ('لَوْلا', 'COND'): 'اگر نبود',
       ('و', 'P'): 'سوگند به', ('أ', 'EQ'): 'چه', ('كَم', 'INTG'): 'چند', ('أَيْن', 'COND'): 'هر جا',
       ('إِمّا', 'EXL'): 'یا', ('إِمّا', 'COND'): 'اگر',
       ('مِن', 'ZAID'): 'هیچ', ('ب', 'SABAB'): 'به این سبب', ('ما', 'MUDDA'): 'تا وقتی که', ('ما', 'QADR'): 'تا آنجا که',
       ('مَن', 'KIST'): 'چه کسی', ('ما', 'CHIST'): 'چه', ('ما', 'NAFY'): 'نه', ('ما', 'ANKE'): 'آنکه', ('لا', 'SILA'): '',
       ('أَن', 'ZAID_AN'): '', ('ما', 'ZAID_MA'): '', ('لَو', 'WASLI'): 'حتی اگر', ('ل', 'JUHUD'): 'که', ('لَم', 'SHART'): 'نـ'}
PART, TAG = {S.nf(k): v for k, v in PART.items()}, {(S.nf(a), b): v for (a, b), v in TAG.items()}
DEM = {'MS': ('این', 'آن'), 'FS': ('این', 'آن'), 'P': ('اینان', 'آنان'), 'MD': ('این دو', 'آن دو'), 'FD': ('این دو', 'آن دو')}

# QAC این اسم‌های عام را نامِ خاص گرفته؛ حکم دارند و معنایشان نشان داده می‌شود
COMMON = {S.nf(x) for x in ('جَنَّة', 'إِسْلام', 'مُسْلِم', 'سِلْم', 'مَدِينَة', 'جاهِلِيَّة', 'بَعْل')}


def particle(lem, feat, segs):
    tag = feat.split('|')[0]
    if tag == 'DEM' and lem == S.nf('ذا'):  # ذلك، أولئك: لامِ دوری یا کافِ خطاب = دور
        return DEM[feat.split('|')[-1]][any(f.startswith(('DIST', 'ADDR')) for _, _, f in segs)]
    if lem in (S.nf('ك'), S.nf('ما')) and {S.nf('ك'), S.nf('ما')} <= {S.nf(m[1]) for _, _, f in segs if (m := re.search(r'LEM:([^|]+)', f))}:
        return 'چنان‌که' if lem == S.nf('ك') else ''  # كما
    if tag == 'PREV' and any(S.nf('إِنّ') in f or S.nf('أَنّ') in f for _, _, f in map(lambda x: (0, 0, S.nf(x[2])), segs)):
        return 'تنها'  # إنما
    return TAG.get((lem, tag), PART.get(lem, lem))
PRON = {'1S': 'من', '1P': 'ما', '2MS': 'تو', '2FS': 'تو', '2D': 'شما', '2MP': 'شما', '2FP': 'شما', '3MS': 'او', '3FS': 'او',
        '3D': 'آن دو', '3MP': 'آنان', '3FP': 'آنان', '3MD': 'آن دو', '3FD': 'آن دو', '2MD': 'شما'}


def short(r):
    if r.startswith('خاص:') and '=' in r:  # حکمِ خاص: «… = معنا»
        r = r.split('=')[1]
    r = re.sub(r'^خاص:\s*', '', r)
    r = re.sub(r'[«»‹›]', '', r).strip()
    r = re.split(r'[:؛(]| یعنی ', r)[0]
    r = r.split('،')[0].strip(' .')
    return r[:28] + ('…' if len(r) > 28 else '')


GL = {}  # معنای کوتاهِ هر حکم (فشردهٔ همان متنِ حکم؛ Haiku، وارسی‌شده): method/mizan/glosses.tsv
try:
    for l in open(S.M / 'mizan/glosses.tsv', encoding='utf-8'):
        k, g = l.rstrip('\n').split('\t', 1)
        GL[k] = g
except FileNotFoundError:
    pass


def gl(v, pos=''):
    g = GL.get(hashlib.sha1(v['reading'].encode()).hexdigest()[:10]) or short(v['reading'])
    m = dict(x.split(':', 1) for x in g.split('|')) if g.startswith('N:') else None  # لِمِ آمیختهٔ QAC: «N:چوبدستی|V:سرپیچی کردن»
    return (m.get(pos) or ' / '.join(m.values())) if m else g


def load():
    by_lem, by_root = S.verdicts()
    spec = collections.defaultdict(list)
    for l in open(S.M / 'mizan/verdicts.jsonl', encoding='utf-8'):
        v = json.loads(l)
        if v.get('scope') == 'خاص' and v['by'] == 'میزان' and v['label'] in RANK:
            for x in v['lem']:
                for e in v['evidence']:
                    spec[(S.nf(x), e)].append(v)
    byk = {hashlib.sha1(v['reading'].encode()).hexdigest()[:10]: v for vs in list(spec.values()) for v in vs}
    for l in open(S.M / 'mizan/spec-extra.tsv', encoding='utf-8'):
        if not l.startswith('#'):
            k, lem, refs = l.rstrip('\n').split('\t')
            if k not in byk:  # نشستِ قرائت حکم را عوض کرده: این سطر کهنه است
                print(f'spec-extra: حکمِ {k} ({lem}) دیگر نیست', file=sys.stderr)
                continue
            for r in refs.split():
                if not spec[(S.nf(lem), r)]:
                    spec[(S.nf(lem), r)].append(byk[k])
    return by_lem, by_root, spec

# نقشی که QAC ندارد یا نادرست دارد (لای نهی، منِ فراگیر، ذلك بأنّ، ما دام، ضمیرِ شأن)؛ هر جا دستی دیده شده
ROLE = dict(l.rstrip('\n').split('\t') for l in open(S.M / 'mizan/roles.tsv', encoding='utf-8') if '\t' in l)
ROLE_LEM = {k: S.nf(v) for k, v in {'PRO': 'لا', 'ZAID': 'مِن', 'SABAB': 'ب', 'MUDDA': 'ما', 'QADR': 'ما',
                                           'KIST': 'مَن', 'CHIST': 'ما', 'NAFY': 'ما', 'ANKE': 'ما', 'SILA': 'لا',
                                           'CERT': 'إِن', 'ZAID_AN': 'أَن', 'ZAID_MA': 'ما', 'WASLI': 'لَو', 'JUHUD': 'ل', 'SHART': 'لَم', 'LANAFY': 'لا'}.items()}


def words(s):
    W = collections.OrderedDict()
    for l in open(S.M / 'fix/morphology.txt', encoding='utf-8'):
        loc, form, pos, feat = l.rstrip('\n').split('\t')
        a, b, w, _ = map(int, loc.split(':'))
        if a == s:
            role, _, shan = ROLE.get(f'{a}:{b}:{w}', '').partition('+')
            if shan and 'PRON' in feat:
                feat = 'SHAN'  # ضمیرِ شأن به کسی برنمی‌گردد: معنا ندارد، ولی حرفش در متن می‌ماند
            if role in ROLE_LEM and f'LEM:{ROLE_LEM[role]}|' in S.nf(feat) + '|':
                feat = role + '|' + feat.split('|', 1)[1]
            if role.startswith('=') and 'ROOT:' in feat:
                feat += '|CORE:' + role[1:]
            W.setdefault((b, w), []).append((form, pos, feat))
    return W


def gloss(segs, ref, V, prev=''):
    by_lem, by_root, spec = V
    ar = ''.join(f for f, _, _ in segs)
    pre, core, suf, lab, note, ev = [], None, [], None, '', None
    idh = any(f'LEM:{S.nf("إِذ")}' in S.nf(f) for _, _, f in segs) and any('ROOT:' in f for _, _, f in segs)  # يومئذ
    for form, pos, feat in segs:
        lem = re.search(r'LEM:([^|]+)', feat)
        lem = S.nf(lem.group(1)) if lem else None
        if 'PRON' in feat:
            g = PRON.get(feat.split('|')[-1], '')
            if 'SUFF' in feat or core:
                suf.append(g)
            else:
                core = g  # ضمیرِ جدا (هو، هم) خودش هسته است
        elif lem and ('ROOT:' in feat or feat.startswith(('PN|', 'LEM:', 'NV|'))):
            sp = [v for v in spec.get((lem, ref), [])]
            vs = sp or by_lem.get(lem, [])  # نه حکمِ ریشه: ریشه لِم‌های بی‌ربط را یکی می‌کند (بررة ≠ برّ)
            if lem == S.nf('أَيّ') and any('|ATT|' in f'|{x}|' or x.startswith('ATT') for _, _, x in segs):
                core, pre = 'ای', [x for x in pre if x != 'ای']  # يا أيها
                continue
            if len(vs) > 1 and not sp and lem == S.nf('عالَم'):  # حکم خودش شرط را گفته: «رب العالمين» / به‌تنهایی
                vs = [v for v in vs if ('«رب العالمين»' in v['reading']) == (prev == S.nf('رَبّ'))] or vs
            pin = feat.split('CORE:')[1] if 'CORE:' in feat else ''  # معنای همین جا (roles.tsv)؛ اگر یکی از حکم‌هاست، رنگ و شرحش هم همان
            if pin == '?':  # حکمِ این لِم برای این‌جا نیست و حکمِ دیگری هم نداریم: صورتِ عربی، بی‌رنگ
                vs = []
            elif not sp:
                vs = [v for v in vs if gl(v, pos) == pin] or vs
            if vs:
                ev = (lem, re.search(r'ROOT:([^|]+)', feat), list(dict.fromkeys(e for v in vs for e in v['evidence'])))
                rk = lambda v: RANK.get(v['label'], -1)
                if sp or len(vs) == 1:
                    v = max(vs, key=rk)
                    core, lab, note = gl(v, pos), CODE.get(v['label']), v['reading']
                else:  # چند حکمِ عام برای یک لِم (مثلاً بَرّ = خشکی / نیکوکار): هر دو، با رنگِ پایین‌تر
                    core = ' / '.join(dict.fromkeys(gl(v, pos) for v in vs))
                    lab, note = CODE.get(min(vs, key=rk)['label']), ' | '.join(v['reading'] for v in vs)
                if 'PN|' in feat and lem not in COMMON:
                    core = S.bare(lem)  # نامِ خاص خودش می‌ماند
                if pin:
                    core = pin
                if lem == S.nf('يَوْم') and idh:
                    core = 'آن روز'
            else:
                core, lab, note = lem, 'none', 'بی‌حکم: واژه‌نامه هنوز برای این واژه حکمی ندارد'
        elif lem and lem != 'ال' and not (idh and lem == S.nf('إِذ')):
            g = particle(lem, S.nf(feat), segs)
            (suf if core else pre).append(g)
    g = ' '.join(x for x in pre + ([core] if core else []) + [f'‹{x}›' for x in suf if x] if x)
    return {'a': ar, 'g': g, 'l': lab, 'n': note, 'ev': ev}


def har(segs, nxt):
    """كلّ پیش از نکره یا موصول = هر؛ پیش از «ال»، ضمیر، اشاره، یا با تنوین = همه (حکم: «همه، هر»)."""
    me = [S.nf(f) + '|' for _, _, f in segs if f'LEM:{S.nf("كُلّ")}|' in S.nf(f) + '|']
    f = '|'.join(x for _, _, x in nxt)
    return bool(me and nxt) and 'INDEF' not in me[0] and not any('PRON' in x for _, _, x in segs) and not re.search(r'DET\||DEM\||PN\|', f)


def surah(s, V=None):
    V = V or load()
    out, prev, W = collections.OrderedDict(), '', words(s)
    for (b, w), segs in W.items():
        g = gloss(segs, f'{s}:{b}', V, prev)
        if har(segs, W.get((b, w + 1), [])):
            g['g'] = re.sub(r'همه$', 'هر', g['g'])
        if any(f.startswith('COND') for x in (segs, W.get((b, w - 1), [])) for _, _, f in x):
            g['g'] = g['g'].replace('نـ (گذشته)', 'نـ')  # إن لم، لئن لم، من لم: شرط، نه گذشته
        if g['g'].endswith('جز، نا') and (any(f.startswith('P|') for _, _, f in segs) and 'با/به' in g['g'] or re.search('INDEF', segs[-1][2] + W.get((b, w + 1), [('', '', '')])[-1][2]) and out.get(b) and out[b][-1]['g'] == 'از'):
            g['g'] = 'بی، بدونِ'  # بغير علم، من غير سوء
        out.setdefault(b, []).append(g)
        prev = next((S.nf(m.group(1)) for _, _, f in segs if 'ROOT:' in f and (m := re.search(r'LEM:([^|]+)', f))), '')
    return out


def test():
    V = load()
    g = lambda r: (lambda s, b, w: surah(s, V)[b][w - 1]['g'])(*map(int, r.split(':')))
    for r, want in {'2:2:1': 'آن', '109:1:2': 'ای', '112:3:1': 'نـ (گذشته)', '16:86:19': 'همانا دروغ‌گو', '20:121:11': 'باغِ پر درخت', '24:2:22': 'و باید حاضر بودن، گواهی دادن',
                    '1:2:4': 'آسمان‌ها و زمین', '29:28:14': 'مردمان، گروه‌ها', '86:4:1': 'نه', '38:26:11': 'و نباید', '64:5:8': 'پس چشیدن ‹آنان›', '64:11:3': 'هیچ', '64:16:3': 'تا آنجا که',
                    '64:6:2': 'به این سبب که', '64:18:3': 'و آنچه حاضر است', '5:24:7': 'تا وقتی که', '45:28:2': 'هر', '17:36:12': 'همه', '16:69:4': 'همه', '2:20:23': 'هر', '45:34:4': 'چنان‌که', '45:28:10': 'امروز', '45:32:14': 'چه',
                    '45:23:18': 'پس چه کسی', '45:17:10': 'آنکه', '45:5:15': 'حالِ بی‌رُستنیِ زمین ‹او›', '39:38:3': 'چه کسی', '37:102:6': 'ای پسر ‹من›', '56:87:1': 'بازگرداندن ‹شما› ‹او›', '56:23:1': 'مانندِ همانندها', '56:75:1': 'پس', '56:65:4': 'خردشده', '56:27:2': 'دستِ راست',
                    '30:55:9': 'پارهٔ کوتاهِ زمان', '30:55:3': 'لحظهٔ وعده‌شده', '45:27:8': 'آن روز', '72:11:5': 'فروتر از', '9:31:6': 'جدا از، به جای', '88:21:2': 'همانا تنها', '12:3:11': 'و همانا', '12:65:10': 'چه', '12:23:20': 'همانا', '12:39:1': 'ای همراه، همنشین',
                    '12:96:2': '', '12:17:16': 'و حتی اگر', '12:76:16': 'که گرفتن', '12:60:2': 'نـ', '48:13:2': 'نـ', '2:6:8': 'نـ (گذشته)', '12:86:4': 'پخش و پراکنده ‹من›', '12:15:2': 'بردن ‹آنان›', '12:76:4': 'ظرف',
                    '12:56:10': 'به کسی رساندن', '2:134:4': 'گذشتن', '18:64:9': 'پیِ چیزی گرفتن', '12:3:5': 'سرگذشت، گزارش', '20:81:9': 'پس فرود آمدن', '2:228:7': 'روا بودن', '60:1:47': 'میانه', '30:21:9': 'تا آرام گرفتن ‹شما›',
                    '2:279:12': 'اصلِ مال', '3:120:4': 'بدحال کردن ‹آنان›', '2:25:34': 'پایدار و ماندگار', '102:8:5': 'نعیم، بیشتر در آخرت / نعمت و خوشی', '66:5:10': 'خود را سپرده', '20:5:4': 'استوار نشستن', '20:22:8': 'بی، بدونِ', '22:3:7': 'بی، بدونِ', '4:81:10': 'جز، نا',
                    '20:94:2': 'ای پسرِ مادر ‹من›', '20:97:9': 'نه', '20:117:8': 'پس نباید', '20:99:12': 'نزدِ ‹ما›', '2:120:8': 'از پی رفتن', '114:4:3': 'سخنِ پنهانیِ برانگیزنده'}.items():
        assert g(r) == want, (r, g(r), want)
    assert 'سرپیچی' in g('20:121:12') and 'تکیه‌گاه' in g('26:32:2'), (g('20:121:12'), g('26:32:2'))
    qac = {}  # متنِ عربیِ هر واژه نباید حرفی کم یا زیاد داشته باشد (یک بار ضمیرِ شأن را از متن انداختیم)
    for l in open(S.M / 'fix/morphology.txt', encoding='utf-8'):
        loc, form = l.split('\t')[:2]
        k = tuple(map(int, loc.split(':')[:3]))
        qac[k] = qac.get(k, '') + form
    for s in range(1, 115):
        for b, ws in surah(s, V).items():
            for i, w in enumerate(ws, 1):
                assert w['a'] == qac[s, b, i], (s, b, i, w['a'], qac[s, b, i])
    print('ok')


if __name__ == '__main__':
    if sys.argv[1:] == ['test']:
        sys.exit(test())
    args = [a for a in sys.argv[1:] if a != '--json']
    V = load()
    for a in args:
        d = surah(int(a), V)
        if '--json' in sys.argv:
            print(json.dumps(d, ensure_ascii=False))
            continue
        for b, ws in d.items():
            print(f'{a}:{b}  ' + '  ·  '.join(f"{w['a']} = {w['g']} [{w['l'] or '-'}]" for w in ws))
