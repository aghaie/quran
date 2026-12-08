#!/usr/bin/env python3
"""لغتِ کهن و ریشهٔ سامی: شاهد، نه داور. هیچ خروجی‌ای از این‌جا برچسب را بالا نمی‌برد.
  lugha.py <ریشه>          همهٔ لایه‌ها: مقاییس، العین، سامی، وام‌واژه (راغب جدا، با نشانِ تفسیر)
  lugha.py maqayis|ayn|raghib|sem|lane|shir <ریشه>
     sem = سامی: Zenodo + سریانی (Payne Smith) + آرامی (Jastrow) + گعز (Dillmann)
     lane = Lane (لسان، تاج، صحاح…)؛ shir = بیت‌های شعرِ پیش از اسلام (مفضلیات، اصمعیات، معلقات)
     kitabe = کتیبه‌های صفائی (عربیِ شمالیِ کهن، پیش از اسلام؛ OCIANA 2017)
     misri = مصریِ میانه: واژه‌های هم‌حرف در واژه‌نامهٔ گاردینر (scripts/gardiner.py -a)
  lugha.py kutub <ریشه>     هفت لغت‌نامهٔ دیگر (OpenITI): تهذیب، جمهره، صحاح، أساس، نهایه، لسان، تاج؛ یا یکی: lugha.py lisan <ریشه>
     (صحاح، لسان و تاج از العین و تهذیب نقل می‌کنند: با هم یک گواه‌اند، نه سه)
  lugha.py gharib <واژه>    واژه در کهن‌ترین کتاب‌های غریب و معانیِ قرآن (مسائل نافع، زید، فرّاء، ابوعبیده، اخفش، ابن‌قتیبه، زجّاج، سجستانی، اللغات، وجوه) و المحکم و المخصص
     این‌ها زبان‌شناس‌اند ولی از قرآن اثر گرفته‌اند: میانِ لغت و تفسیر
  lugha.py harf <حرف>     معانیِ حرف: الجنی الدانی و مغنی (اول سرشماریِ معناها)؛ --full متنِ کامل
  lugha.py farq <واژه>     فروقِ عسکری: سرفصل‌هایی که واژه در آن‌هاست، با متن
  lugha.py loan <واژه>     وام‌واژه بودن از دیدِ ویکی‌واژه
  lugha.py cover           پوششِ هر منبع روی ریشه‌های قرآن
  lugha.py test            خودآزمایی
  lugha.py fetch           دریافتِ دوبارهٔ داده‌ها در method/ext/lugha/
نشانِ ⟦ق⟧ پیش از جمله: آن جمله به آیه استناد می‌کند؛ تفسیرِ پنهان است، گواهِ لغوی نیست.
"""
import csv, json, os, re, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, 'method/ext/lugha/')
OI = 'https://raw.githubusercontent.com/OpenITI/'
BOOKS = {
 'maqayis': ('مقاییس اللغة، ابن‌فارس (م ۳۹۵)', '0400AH/HEAD/data/0395IbnFarisQazwini/0395IbnFarisQazwini.MucjamMaqayis/0395IbnFarisQazwini.MucjamMaqayis.Shamela0021710-ara1'),
 'ayn': ('کتاب العین، خلیل (م ۱۷۰)', '0175AH/HEAD/data/0170KhalilFarahidi/0170KhalilFarahidi.Cayn/0170KhalilFarahidi.Cayn.Shamela0001682-ara1'),
 'raghib': ('المفردات، راغب (م ۵۰۲) — در ردیفِ تفسیر، نه لغت', '0525AH/HEAD/data/0502RaghibIsbahani/0502RaghibIsbahani.Mufradat/0502RaghibIsbahani.Mufradat.Shamela0023636-ara1'),
 'jana': ('الجنی الدانی، مرادی (م ۷۴۹)', '0750AH/HEAD/data/0749BadrDinMisriMuradi/0749BadrDinMisriMuradi.JanaDani/0749BadrDinMisriMuradi.JanaDani.Shamela0026099-ara1'),
 'mughni': ('مغنی اللبیب، ابن‌هشام (م ۷۶۱)', '0775AH/HEAD/data/0761JamalDinIbnHisham/0761JamalDinIbnHisham.MughniLabib/0761JamalDinIbnHisham.MughniLabib.Shia003952Vols-ara1'),
 'furuq': ('الفروق اللغویة، ابوهلال عسکری (م حدود ۳۹۵)', '0400AH/HEAD/data/0395AbuHilalCaskari/0395AbuHilalCaskari.FuruqLughawiyya/0395AbuHilalCaskari.FuruqLughawiyya.Shamela0010414-ara1'),
}
# کتاب‌های افزودهٔ OpenITI در method/ext/lugha/oi/ (نامِ فایل = آخرین بخشِ مسیر). نام: (برچسب، مسیر، الگوی سرواژه؛ None = فقط جست‌وجوی واژه یا بیت)
OIX = {
 'tahdhib': ('تهذیب اللغة، ازهری (م ۳۷۰)', '0375AH/HEAD/data/0370AbuMansurAzhari/0370AbuMansurAzhari.TahdhibLugha/0370AbuMansurAzhari.TahdhibLugha.JK007040-ara1', r'# ([ء-ي]{2,5}) :'),
 'jamhara': ('جمهرة اللغة، ابن‌درید (م ۳۲۱)', '0325AH/HEAD/data/0321IbnDuraydAzdi/0321IbnDuraydAzdi.JamharatLugha/0321IbnDuraydAzdi.JamharatLugha.JK007100-ara1', r'#? ?(?:\| \( |\[ )((?:[ء-ي] ?){2,5}?) ?[)\]]'),
 'sihah': ('الصحاح، جوهری (م ۳۹۳)', '0400AH/HEAD/data/0393IbnHammadJawhari/0393IbnHammadJawhari.SihahTajLugha/0393IbnHammadJawhari.SihahTajLugha.Masaha000955Vols-ara1', r'# ([ء-ي]{2,5})\s*$'),
 'asas': ('أساس البلاغة، زمخشری (م ۵۳۸): معنای اصلی جدا از مجاز', '0550AH/HEAD/data/0538JarAllahZamakhshari/0538JarAllahZamakhshari.AsasBalagha/0538JarAllahZamakhshari.AsasBalagha.JK007032-ara1', r'# ([ء-ي]{2,5})\s*$'),
 'nihaya': ('النهایة فی غریب الحدیث، ابن‌اثیر (م ۶۰۶): واژه در حدیث', '0625AH/HEAD/data/0606IbnAthirMajdDin/0606IbnAthirMajdDin.NihayaFiGharib/0606IbnAthirMajdDin.NihayaFiGharib.Shamela0023691-ara1', r'### \| \(([ء-ي]{2,6})\)'),
 'lisan': ('لسان العرب، ابن‌منظور (م ۷۱۱): گردآوری', '0725AH/HEAD/data/0711IbnManzurIfriqi/0711IbnManzurIfriqi.LisanCarab/0711IbnManzurIfriqi.LisanCarab.Shamela0001687-ara1.mARkdown', r'### \$ ([ء-ي]{2,6}):'),
 'taj': ('تاج العروس، زبیدی (م ۱۲۰۵): گردآوری', '1225AH/HEAD/data/1205MurtadaZabidi/1205MurtadaZabidi.TajCarus/1205MurtadaZabidi.TajCarus.JK007140-ara1', r'# \| ?[(\[]? ?((?:[ء-ي] ?){2,6})[)\]]? ?\s*$'),
 # غریب و معانیِ قرآن و لغت‌نامه‌های بی‌سرواژهٔ ریشه‌ای: فقط `gharib <واژه>`
 'muhkam': ('المحکم، ابن‌سیده (م ۴۵۸)', '0475AH/HEAD/data/0458IbnSidaMursi/0458IbnSidaMursi.MuhkamWaMuhit/0458IbnSidaMursi.MuhkamWaMuhit.JK006962-ara1', None),
 'mukhassas': ('المخصص، ابن‌سیده (م ۴۵۸): موضوعی', '0475AH/HEAD/data/0458IbnSidaMursi/0458IbnSidaMursi.Mukhassas/0458IbnSidaMursi.Mukhassas.JK000849-ara1', None),
 'nafi': ('مسائل نافع بن الأزرق، منسوب به ابن‌عباس: واژه با بیت', '0075AH/HEAD/data/0068CabdAllahIbnCabbas/0068CabdAllahIbnCabbas.GharibQuran/0068CabdAllahIbnCabbas.GharibQuran.Shamela0023622-ara1', None),
 'zayd': ('غریب القرآن، منسوب به زید بن علی (م ۱۲۲)', '0125AH/HEAD/data/0122ZaydIbnCali/0122ZaydIbnCali.TafsirGharibQuran/0122ZaydIbnCali.TafsirGharibQuran.Zaydiyya0000297-ara1', None),
 'farra': ('معانی القرآن، فرّاء (م ۲۰۷): گویشِ قبیله‌ها', '0225AH/HEAD/data/0207IbnZiyadFarra/0207IbnZiyadFarra.MacaniQuran/0207IbnZiyadFarra.MacaniQuran.Shamela0023634-ara1', None),
 'majaz': ('مجاز القرآن، ابوعبیده (م ۲۰۹): واژه با شعر', '0225AH/HEAD/data/0209AbuCubayda/0209AbuCubayda.MajazQuran/0209AbuCubayda.MajazQuran.JK010146-ara1', None),
 'akhfash': ('معانی القرآن، اخفش (م ۲۱۵)', '0225AH/HEAD/data/0215AkhfashAwsat/0215AkhfashAwsat.MacaniQuran/0215AkhfashAwsat.MacaniQuran.Shamela0022371-ara1', None),
 'qutayba': ('غریب القرآن، ابن‌قتیبه (م ۲۷۶)', '0300AH/HEAD/data/0276IbnQutaybaDinawari/0276IbnQutaybaDinawari.GharibQuran/0276IbnQutaybaDinawari.GharibQuran.Shamela0003259-ara1', None),
 'zajjaj': ('معانی القرآن وإعرابه، زجّاج (م ۳۱۱)', '0325AH/HEAD/data/0311IbnSariZajjaj/0311IbnSariZajjaj.MacaniQuran/0311IbnSariZajjaj.MacaniQuran.Shamela0000922-ara1', None),
 'sijistani': ('نزهة القلوب، سجستانی (م ۳۳۰)', '0350AH/HEAD/data/0330IbnCuzayzSijistani/0330IbnCuzayzSijistani.GharibQuran/0330IbnCuzayzSijistani.GharibQuran.Tafsir02105-ara1', None),
 'lughat': ('اللغات فی القرآن، ابن‌حسنون (م ۳۸۶): واژه به گویشِ کدام قبیله', '0400AH/HEAD/data/0386IbnHasnunMuqri/0386IbnHasnunMuqri.LughatFiQuran/0386IbnHasnunMuqri.LughatFiQuran.Shamela0009598-ara1', None),
 'wujuh': ('الوجوه والنظائر، ابوهلال عسکری (م ۳۹۵)', '0400AH/HEAD/data/0395AbuHilalCaskari/0395AbuHilalCaskari.WujuhWaNazair/0395AbuHilalCaskari.WujuhWaNazair.Shamela0037586-ara1', None),
 'damghani': ('قاموس القرآن (الوجوه والنظائر)، دامغانی (م ۴۷۸)', '0500AH/HEAD/data/0478IbnMuhammadDamghani/0478IbnMuhammadDamghani.QamusQuran/0478IbnMuhammadDamghani.QamusQuran.ShamAY0034085-ara1', None),
 'nuzha': ('نزهة الأعین النواظر، ابن‌جوزی (م ۵۹۷)', '0600AH/HEAD/data/0597IbnJawzi/0597IbnJawzi.NuzhatAcyun/0597IbnJawzi.NuzhatAcyun.JK007134-ara1', None),
 # دیوان‌ها: در `shir`
 'imru': ('دیوانِ امرؤالقیس', '0025AH/HEAD/data/0001ImruQaysIbnHujr/0001ImruQaysIbnHujr.Diwan/0001ImruQaysIbnHujr.Diwan.JK007512-ara1', None),
 'nabigha': ('دیوانِ نابغهٔ ذبیانی', '0025AH/HEAD/data/0001NabighaDhubyani/0001NabighaDhubyani.Diwan/0001NabighaDhubyani.Diwan.JK007511-ara1', None),
 'tarafa': ('دیوانِ طرفه', '0025AH/HEAD/data/0001TarafaIbnCabd/0001TarafaIbnCabd.Diwan/0001TarafaIbnCabd.Diwan.JK007518-ara2', None),
 'zuhayr': ('دیوانِ زهیر', '0025AH/HEAD/data/0001ZuhayrIbnAbiSulma/0001ZuhayrIbnAbiSulma.Diwan/0001ZuhayrIbnAbiSulma.Diwan.JK007516-ara1', None),
 'antara': ('دیوانِ عنتره', '0025AH/HEAD/data/0001CantaraIbnShaddad/0001CantaraIbnShaddad.Diwan/0001CantaraIbnShaddad.Diwan.JK007526-ara1', None),
 'amr': ('دیوانِ عمرو بن کلثوم', '0025AH/HEAD/data/0001CamrIbnKulthum/0001CamrIbnKulthum.Diwan/0001CamrIbnKulthum.Diwan.JK007524-ara1', None),
 'harith': ('دیوانِ حارث بن حلزه', '0025AH/HEAD/data/0001HarithIbnHilliza/0001HarithIbnHilliza.Diwan/0001HarithIbnHilliza.Diwan.JK007505-ara1', None),
 'taabbata': ('دیوانِ تأبط شرا', '0025AH/HEAD/data/0001TaabbataSharran/0001TaabbataSharran.Diwan/0001TaabbataSharran.Diwan.JK007513-ara1', None),
 'acsha': ('دیوانِ اعشی', '0025AH/HEAD/data/0007MaymunIbnQaysAcsha/0007MaymunIbnQaysAcsha.Diwan/0007MaymunIbnQaysAcsha.Diwan.JK007503-ara1.completed', None),
 'hudhali': ('دیوانِ هذلیان', '0725AH/HEAD/data/0725Anonymous/0725Anonymous.DiwanHudhaliyyin/0725Anonymous.DiwanHudhaliyyin.Sham19Y0017904-ara1', None),
 'jamharat-ashcar': ('جمهرة أشعار العرب، قرشی', '0175AH/HEAD/data/0170AbuZaydQurashi/0170AbuZaydQurashi.JamharatAshcarCarab/0170AbuZaydQurashi.JamharatAshcarCarab.JK006912-ara1', None),
 'labid': ('دیوانِ لبید (مخضرم: پیش و پس از اسلام)', '0050AH/HEAD/data/0041LabidIbnRabica/0041LabidIbnRabica.Diwan/0041LabidIbnRabica.Diwan.JK007538-ara2', None),
 'khansa': ('دیوانِ خنساء (مخضرم)', '0025AH/HEAD/data/0024TumadirBinCamrKhansa/0024TumadirBinCamrKhansa.Diwan/0024TumadirBinCamrKhansa.Diwan.JK007532-ara1', None),
 'kacb': ('دیوانِ کعب بن زهیر (مخضرم)', '0050AH/HEAD/data/0026KacbIbnZuhayr/0026KacbIbnZuhayr.Diwan/0026KacbIbnZuhayr.Diwan.JK007537-ara1', None),
 'hassan': ('دیوانِ حسان بن ثابت (مخضرم؛ شعرِ اسلامی‌اش از قرآن اثر گرفته)', '0075AH/HEAD/data/0054HassanIbnThabit/0054HassanIbnThabit.Diwan/0054HassanIbnThabit.Diwan.JK007534-ara1', None),
}
DICTS = [b for b, v in OIX.items() if v[2]]
GHARIB = ['nafi', 'zayd', 'farra', 'majaz', 'akhfash', 'qutayba', 'zajjaj', 'sijistani', 'lughat', 'wujuh', 'damghani', 'nuzha', 'muhkam', 'mukhassas']
def path(b): return D + 'oi/' + OIX[b][1].rsplit('/', 1)[1] if b in OIX else D + b + '.txt'
def label(b): return (OIX.get(b) or BOOKS[b])[0]
CSV_URL ='https://zenodo.org/api/records/14160276/files/SemiticRootDerivations.csv/content'
LOAN_FROM = ['Aramaic', 'Classical Syriac', 'Imperial Aramaic', 'Nabataean Aramaic', 'Old Aramaic', "Ge'ez", 'Hebrew', 'Biblical Hebrew',
 'Old South Arabian', 'Akkadian', 'Middle Persian', 'Old Persian', 'Parthian', 'Middle Iranian languages', 'Iranian languages',
 'Ancient Greek', 'Koine Greek', 'Latin', 'Coptic', 'Egyptian', 'Northwest Semitic languages', 'Phoenician', 'Sanskrit']

# ---------- متن و کلیدِ ریشه
def bare(s): return re.sub('[ؐ-ًؚ-ٰٟۖ-ۭـ]', '', s).replace('ٱ', 'ا')
def key(r):
    """کلیدِ دقیق: همزه‌ها یکی، مضاعف فشرده (ردد=رد)."""
    r = re.sub('[^ء-ي]', '', bare(r)); r = re.sub('[أإآؤئء]', 'ء', r).replace('ى', 'ي')
    if r[:1] == 'ا': r = 'ء' + r[1:]
    return r[:2] if len(r) == 3 and r[1] == r[2] else r
def loose(r):
    """کلیدِ گشاد برای ریشه‌های معتل و مهموزِ پایانی: و/ي/ا/ء یکی (بلو = بلوي = بلى)."""
    k = re.sub('[اوي]', 'W', key(r)); return k[:1] + re.sub('[Wء]+$', 'W', k[1:])
QUR = re.compile(r'[{﴿]|قال (الله )?(تعالى|عز|جل)|قوله (تعالى|عز|جل|سبحانه)|وقوله[: ]|قول الله|التنزيل|عز وجل|جل ثناؤه|جل وعز')
def clean(lines):
    t = ' '.join(l[2:] for l in lines if l[:2] in ('# ', '~~') and not l.startswith('# PageV'))
    return re.sub(r'\s+', ' ', re.sub(r'PageV\d+P\d+|ms\d+|«\d+»', '', t)).strip()
def flag(t): return '\n'.join(('⟦ق⟧ ' if QUR.search(s) else '') + s for s in re.split(r'(?<=[.؛]) ', t) if s)
_c = {}
def raw(b):
    if b not in _c:
        p = path(b)
        if not os.path.exists(p): sys.exit(f'{p} نیست؛ اول: python3 scripts/lugha.py fetch')
        _c[b] = open(p, encoding='utf8').read().split('#META#Header#End#')[1].split('\n')
    return _c[b]
AYN_STOP = set('أي قال قوله أراد يريد معناه أقول فيقال وهي قلت فقال تقول قالوا تعالى وهو لا ألا أما إي ومنه فإن وإن'.split())   # «قال:» در آغازِ بند سرواژه نیست
def book(b):
    """[(سرواژه، متن)]"""
    if ('e', b) in _c: return _c['e', b]
    out, head, buf = [], None, []
    def push():
        if head and (t := clean(buf)): out.append((head, t))
    if b in OIX:   # سرواژه با الگوی هر کتاب؛ سرفصلِ دیگرِ ### مدخل را می‌بندد
        rx = re.compile(OIX[b][2])
        for l in raw(b):
            m = rx.match(l)
            if m and not (b == 'tahdhib' and (m[1] in AYN_STOP or (len(m[1]) > 3 and m[1][0] in 'وف'))): push(); head, buf = m[1].replace(' ', ''), ['# ' + l[m.end():]]
            elif l.startswith('### '): push(); head, buf = None, []
            else: buf.append(l)
        push(); _c['e', b] = out; return out
    for l in raw(b):
        h = re.sub(r'ms\d+', '', l[5:]).strip(' |') if l.startswith('### ') else None
        if b == 'ayn':
            if h is not None: push(); head, buf = None, []; continue
            m = re.match(r'# ([ء-ي]{2,5})(?:، [ء-ي، ]{2,20})?\s?:', l)   # سرواژه در آغازِ بند: «حقل: …»
            if m and m[1] not in AYN_STOP and not (len(m[1]) > 3 and m[1][0] in 'وي'): push(); head, buf = m[1], []
        elif h is not None:
            w = re.sub('[^ء-ي ]', '', h).strip()
            if re.fullmatch('[ء-ي]{2,6}', w) and w != 'باب' and w != 'كتاب': push(); head, buf = w, []; continue
            if w: push(); head, buf = None, []
            continue   # سرفصلِ عددی یا خالی = دنبالهٔ همان مدخل
        buf.append(l)
    push(); _c['e', b] = out; return out
def entry(b, r):
    e = book(b); x = [p for p in e if key(p[0]) == key(r)]
    return (x, '') if x else ([p for p in e if loose(p[0]) == loose(r)], '≈ ')

# ---------- سامی
# قانونِ آوایی: نیاسامی ← عربی. س از دو هم‌خوان آمده (š و s)
PS = dict(zip('ʾbtṯgḥḫdḏrzšsśṣḍṭẓʿġpqklmnhwy', 'ءبتثجحخدذرزسسشصضطظعغفقكلمنهوي'))
def ps2ar(s):
    import unicodedata as U
    s = re.sub(r'[\[(].*', '', s.split('/')[-1])
    s = s.replace('ṯ̣', 'ẓ').replace('ṱ', 'ẓ').replace('ṣ́', 'ḍ').replace('ŝ', 'ḍ').replace('ḳ', 'q').replace('ʔ', 'ʾ').replace('ʕ', 'ʿ').replace('ʼ', 'ʾ').replace('ʻ', 'ʿ')
    return ''.join(PS.get(c, '') for c in U.normalize('NFC', s))
def zen():
    if 'z' not in _c:
        g = {}
        for x in list(csv.reader(open(D + 'semitic-zenodo.csv', encoding='utf8')))[1:]: g.setdefault((x[1], x[2], x[3]), []).append((x[5], x[7]))
        _c['z'] = g
    return _c['z']
def wik():
    if 'w' not in _c: _c['w'] = json.load(open(D + 'wiktionary.json', encoding='utf8'))
    return _c['w']
BW = dict(zip("btvjHxd*rzs$SDTZEgfqklmnhwyYA'p", 'بتثجحخدذرزسشصضطظعغفقكلمنهوييااة'))
def bw(f): return ''.join(BW.get(c, '') for c in re.sub(r'\[.*|\^', '', f).replace('A_', 'A')) + ' ' + ''.join(re.findall(r'\[.*?\]', f)).lower()   # آوانویسیِ داده، بی‌اعراب
def sem(r):
    out = []
    for (i, w, p), refl in zen().items():
        if key(ps2ar(p)) == key(r):
            ar = [bw(f) for l, f in refl if l == 'arabic']
            out.append(f'*{w} ' + ('[عربی در داده: ' + '، '.join(ar) + ']' if ar else '[واژهٔ عربی در داده نیست: فقط هم‌حرف است]') + '  ' + '؛ '.join(f'{l} {f}' for l, f in refl if l != 'arabic') + '  (Zenodo)')
    for t, s in wik()['sem'].items():
        n = t.split('/')[-1]
        if key(ps2ar(n)) != key(r): continue
        gl = re.sub(r'\{\{.*?\}\}|[\[\]]', '', ' / '.join(re.findall(r'^# (.*)', s, re.M)))
        ds = []
        for m in re.finditer(r'\{\{desc(?:tree)?\|([\w-]+)\|([^{}]*)\}\}', s):
            a = m[2].split('|'); kv = dict(x.split('=', 1) for x in a if '=' in x); f = next((x for x in a if '=' not in x and x), '') or kv.get('alt', '')
            if kv.get('bor') or m[1] not in ('ar', 'he', 'hbo', 'arc', 'syc', 'akk', 'gez', 'uga', 'phn', 'sem-srb', 'sem-sab', 'ebl'): continue
            ds.append(f"{m[1]} {f}" + (f" {kv.get('tr') or kv.get('ts')}" if kv.get('tr') or kv.get('ts') else '') + (f" ‹{kv['t']}›" if 't' in kv else ''))
        out.append(f'*{n} ‹{gl}›  ' + '؛ '.join(ds) + '  (Wiktionary)')
    for st, gl in wik()['kogan']:
        if any(key(ps2ar(x)) == key(r) for x in re.split('[,/]', st)): out.append(f'{st} ‹{gl}›  (Kogan 2012، از راهِ Wiktionary)')
    return out
def loan(w):
    k = key(w); return [(t, v) for t, v in wik()['loan'].items() if key(t) == k or key(re.sub('^ال', '', t)) == k]
def wikitext(s):
    s = re.sub(r'<ref.*?(/>|</ref>)', '', s, flags=re.S)
    s = re.sub(r'\{\{(?:ety|etymon)\|ar\|(.*)\}\}', r'\1', s)
    s = re.sub(r'\{\{\w+\|([^{}]*)\}\}', lambda m: ' '.join(x for x in m[1].split('|') if not re.match(r'(tree|text|id|sc)=', x)), s)
    return re.sub(r'\s+', ' ', re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]|'''?", r'\1', s)).strip()

# ---------- حروف
NAMES = dict(zip('ءأبتسشفكلمنهويا', 'الهمزة الهمزة الباء التاء السين الشين الفاء الكاف اللام الميم النون الهاء الواو الياء الألف'.split()))
def nh(s): return re.sub('[أإآ]', 'ا', bare(s)).replace('ى', 'ي')
# سرفصل‌های چاپیِ این نسخه‌ها جابه‌جاست؛ آغازِ بخش = نامِ حرف + جملهٔ تعریف
DEF = r'(?:حرف|لفظ|لها|له |اسم|فعل|المشهور|المعروف|اعلم|للنحويين|ذهب|بتخفيف|تكون|في كلام|هذه الألفاظ|بكسر|التي تجر|إذا وقعا?|يكون|\. وذلك)'
MUG = re.compile(r'(?:\(([ء-ي]{1,6})(?:، [ء-ي]+)?\)|\(?(ال[ء-ي]+) المفردة\)?)[^()]{0,45}?(?:على (?:وجهين|ثلاثة|أربعة|خمسة|ستة)|حرف (?:جر|عطف|جواب|نداء|إضراب|تحضيض|نفي|نصب|ينصب|استفهام|موضوع|شرط|ردع|تمن|يقتضي|مركب|مختص|جزم)|ثلاث[ة]? أقسام|حرفية|ملازم|اسم موضوع|اسم ل|حرف يأت|مأخوذ|ثلاث حالات|جارة|مهملة|انتهى مجموع)')
def sections(b):
    """[(نام، متن)]"""
    if ('s', b) in _c: return _c['s', b]
    L, cuts = raw(b), []
    if b == 'mughni':
        t = clean([l for l in L if l[:4] != '### ']); t = t[:t.find('الباب الثاني', 10**5)]
        cuts = [(m.start(), m[1] or m[2]) for m in MUG.finditer(t)]
        out = [(n, t[i:j]) for (i, n), (j, _) in zip(cuts, cuts[1:] + [(len(t), '')])]
    else:
        first = next(i for i, l in enumerate(L) if 'الباب الثاني' in l and l[:3] == '###')
        for i, l in enumerate(L):
            nx = next((x[2:] for x in L[i+1:i+4] if x[:2] in ('# ', '~~') and 'PageV' not in x), '')
            w = re.sub(r'ms\d+|[^ء-ي ]', '', l[5:] if l[:3] == '###' else l[2:]).strip()
            if l[:3] == '###' and w and (re.match(DEF, nx) or (i < first and w in NAMES.values())) and not re.match('تنبي|تنبه|مسأل|فصل|فائد|فرع|الباب', w): cuts.append((i, w.split()[0]))
            elif l[:2] == '# ' and re.fullmatch('[ء-ي]{2,6}', l[2:].strip()) and w not in ('تنبيه', 'ورا') and i > first: cuts.append((i, w))
            elif l.startswith('# الباء حرف مختص') or l.strip() == '# الهمزة': cuts.append((i, l.split()[1]))
        out = [(n, clean([x if x[:3] != '###' else '# ¶' for x in L[i:j]])) for (i, n), (j, _) in zip(cuts, cuts[1:] + [(len(L), '')])]
    _c['s', b] = out; return out
def harf(b, h):
    x = [(n, t) for n, t in sections(b) if n == NAMES.get(h, h) and len(t) > 300] or [(n, t) for n, t in sections(b) if nh(n) == nh(NAMES.get(h, h))]
    return '\n¶ '.join(t for _, t in x)
ORD = r'(?:ال(?:أول|أولى|ثاني|ثانى|ثانية|ثالث|ثالثة|رابع|رابعة|خامس|خامسة|سادس|سادسة|سابع|ثامن|تاسع|عاشر)(?: عشر)?|أحدها|أحدهما|إحداها)'
def senses(t):
    """هر بند از «الأول:» تا ترتیبیِ بعدی، آغازش"""
    c = [m.start() for m in re.finditer(r'(?<![ء-ي])(?:و)?' + ORD + r'(?: ?[:،-]| أن )', t)]
    return [t[i:min(j, i + 130)].strip() for i, j in zip(c, c[1:] + [len(t)])]

# ---------- پوشش، آزمون، دریافت
def qroots():
    c = {}
    for l in open(ROOT + '/method/fix/morphology.txt', encoding='utf8'):
        if m := re.search(r'ROOT:([^|\s]+)', l): c[m[1]] = c.get(m[1], 0) + 1
    return c
def cover():
    q = qroots(); n = len(q); N = sum(q.values()); print(f'ریشه‌های قرآن (QAC): {n}، {N} واژه')
    for b in ('maqayis', 'ayn', 'raghib', *DICTS):
        ex = {key(h) for h, _ in book(b)}; lo = {loose(h) for h, _ in book(b)}
        a = [r for r in q if key(r) in ex]; z = [r for r in q if key(r) not in ex and loose(r) in lo]
        print(f'{b}: دقیق {len(a)}، با کلیدِ معتل {len(z)}، نیست {n-len(a)-len(z)}؛ مدخل‌های کتاب {len(book(b))}')
    s = {r: sem(r) for r in q}; h = [r for r in q if s[r]]; ar = [r for r in h if any('عربی در داده:' in x or '؛ ar ' in x or '  ar ' in x for x in s[r])]
    print(f'سامی: {len(h)} ریشه هم‌حرف ({sum(q[r] for r in h)*100//N}٪ واژه‌ها)؛ با واژهٔ عربیِ ثبت‌شده در خودِ داده {len(ar)}')
    print(f"وام‌واژهٔ ادعاشده در میانِ لِم‌های قرآن: {len(wik()['loan'])}")
SHIR = {'mufaddaliyyat': 'مفضلیات (ضبی، م ۱۶۸)', 'asmaciyyat': 'اصمعیات (م ۲۱۶)', 'muallaqat-anbari': 'معلقات، شرحِ ابن‌انباری (م ۳۲۸)',
        **{b: OIX[b][0] for b in ('imru', 'nabigha', 'tarafa', 'zuhayr', 'antara', 'amr', 'harith', 'taabbata', 'acsha', 'hudhali', 'jamharat-ashcar', 'labid', 'khansa', 'kacb', 'hassan')}}
PRE = '^(وال|فال|بال|كال|لل|ال|و|ف|ب|ل|ك)'
def gharib(w):
    """سطرهایی که خودِ واژه (با پیشوند یا «ال») در آن‌هاست، در کتاب‌های غریب و معانیِ قرآن و المحکم و المخصص."""
    f = {nh(w), nh('ال' + w)}; out = {}
    for b in GHARIB:
        if not os.path.exists(path(b)): continue
        L = raw(b); out[b] = [clean([L[i], *(x for x in L[i+1:i+3] if x[:2] == '~~')]) for i, l in enumerate(L)
                              if l[:2] in ('# ', '~~') and any(x in f or re.sub(PRE, '', x) in f for x in re.findall('[ء-ي]+', nh(l)))]
    return out
def show_gharib(w, n=4):
    for b, x in gharib(w).items():
        print(f'\n## {label(b)}: {len(x)}'); print('\n'.join('• ' + flag(y[:400]).replace('\n', ' ') for y in x[:n]) or 'نیست'); x[n:] and print(f'… +{len(x)-n} (--full)')
def shir(r):
    """فقط سطرِ بیت (دارای ... یا %~%)، نه شرحِ شارح. صورت‌ها: پیشوندِ حرف/فعل، حرفِ علّه میانِ ریشه، پسوندِ کوتاه. ponytail: الگوی تقریبی، نه صرف؛ هم جا می‌اندازد هم بی‌ربط می‌آورد."""
    W = '[اويىءأإآئؤ]{0,2}'; rx = re.compile('[يتنامس]{0,2}' + W.join(re.escape(c) for c in nh(r).replace('ء', 'ا')) + '[اويىةتهكنم]{0,3}')
    out = []
    for b, name in SHIR.items():
        p = path(b)
        if not os.path.exists(p): continue
        for i, l in enumerate(open(p, encoding='utf8'), 1):
            if ('...' in l or '%' in l) and any(rx.fullmatch(w) or rx.fullmatch(re.sub('^(وال|فال|بال|كال|لل|ال|و|ف|ب|ل|ك)', '', w)) for w in re.findall('[ء-ي]+', nh(l))):
                out.append(f"{name}:{i}  {re.sub(r'[#%~()]+|ms\d+', ' ', l).strip()}")
    return out
def sami3(r):
    sys.path.insert(0, os.path.join(ROOT, 'scripts')); import semitic
    return [(n, f(r, False)) for n, f in (('سریانی — Payne Smith 1903', semitic.syriac), ('آرامی — Jastrow 1903', semitic.jastrow), ('گعز — Dillmann 1865', semitic.dillmann))]
def lane(r, n):
    sys.path.insert(0, os.path.join(ROOT, 'method/ext')); import lane as L
    return L.lookup(r, None, n)
def show_sem(r):
    print('\n## سامی (بیرون از قرآن؛ هم‌حرف بودن هم‌ریشگی نیست)'); print('\n'.join(sem(r)) or 'در دادهٔ Zenodo نیست')
    import semitic; tot, h = semitic.peshitta(r, 3); print(f'\n### پشیتا (کتاب‌مقدسِ سریانی): {tot} آیه'); print('\n'.join('• ' + y for y in h) or 'نیست')
    for name, x in sami3(r): print(f'\n### {name}: {len(x)}'); print('\n'.join('• ' + y for y in x[:8]) or 'برخوردی نیست'); x[8:] and print(f'… +{len(x)-8} (scripts/semitic.py)')
def show_shir(r, n=12):
    x = shir(r); print(f'\n## شعرِ پیش از اسلام ({len(x)} بیت؛ بیت گواه است، اصالتش نسنجیده)'); print('\n'.join(x[:n]) or 'بیتی نیست'); x[n:] and print(f'… +{len(x)-n} (--full)')
def show_kitabe(r, n=6):
    sys.path.insert(0, os.path.join(ROOT, 'scripts')); import kitabe
    if not os.path.exists(kitabe.D + 'ociana-safaitic-2017.txt'): return print('\n## کتیبهٔ صفائی: داده نیست (method/ext/README.md)')
    if os.path.exists(kitabe.DIANA):
        E, t = kitabe.lex(r); b = '\n\n'.join(f'[{h}] {x}' for h, x in E); print(f'\n## واژه‌نامهٔ صفائی DIANA، Al-Jallad 2026 ({t}؛ شاهد، نه داور)')
        print((b[:1200] + (f'… (scripts/kitabe.py lex {r})' if len(b) > 1200 else '')) if b else 'این ریشه در واژه‌نامه نیست')
    x, tr = kitabe.by_root(r); print(f'\n## کتیبهٔ صفائی، پیش از اسلام ({tr}: {len(x)}؛ بیشترشان نامِ خاص‌اند؛ ترجمه برداشتِ ویراستار است)')
    print('\n'.join(f'{y[1]}: {y[2]}\n   {y[3][:200]}' for y in x[:n]) or 'نیست'); x[n:] and print(f'… +{len(x)-n} (scripts/kitabe.py)')
def show_misri(r, n=8):
    sys.path.insert(0, os.path.join(ROOT, 'scripts')); import gardiner
    x = gardiner.arabic(r); print(f'\n## مصریِ میانه، واژه‌نامهٔ گاردینر ({len(x)}؛ هم‌حرفیِ تقریبی، نه هم‌ریشگی یا وام؛ ح/خ/ه را جدا بخوان)')
    print('\n'.join(f'pdf {p} · {h}: {l[:180]}' for p, _, h, l in x[:n]) or 'واژهٔ هم‌حرفی نیست'); x[n:] and print(f'… +{len(x)-n} (scripts/gardiner.py -a {r})')
def show_lane(r, n):
    x = lane(r, n); print(f'\n## Lane ({len(x)} مدخل؛ Bd، Jel، Ksh = تفسیر)'); print('\n'.join(f'[{w}] {t}' for w, t in x[:4]) or 'مدخل ندارد'); x[4:] and print(f'… +{len(x)-4} (method/ext/lane.py)')
def test():
    has = lambda b, r, s: any(s in t for _, t in entry(b, r)[0])
    assert has('maqayis', 'رحم', 'الرقة والعطف والرأفة') and not has('maqayis', 'رحم', 'الرحى')      # مرزِ مدخل
    assert has('maqayis', 'دبر', 'آخر الشيء') and has('raghib', 'ذبح', 'شق حلق')
    assert entry('maqayis', 'ردد')[0] and has('ayn', 'لقح', 'ماء الفحل') and not has('ayn', 'لقح', 'حقل')
    assert key('ردد') == 'رد' and key('أمن') == key('ءمن') and key('رأي') != key('روي') and loose('رحو') == loose('رحي')
    assert flag('يقال كذا. قال الله تعالى كذا.').count('⟦ق⟧') == 1
    import semitic; assert semitic.peshitta('زكو')[0] > 50
    import kitabe; assert any('ḏbḥ' in y[2] for y in kitabe.by_root('ذبح')[0])
    assert any('شغفت' in x for x in shir('شغف')) and any(x for n, x in sami3('كتب') if 'Payne' in n) and lane('ذبح', 200)
    for b, r, s in (('lisan', 'رحم', 'الرحمة'), ('taj', 'كتب', 'الكتاب'), ('sihah', 'هوأ', 'هوء'), ('asas', 'بيع', 'باع'), ('jamhara', 'ذمم', 'الذم'), ('nihaya', 'بدو', 'البدو'), ('tahdhib', 'هجع', 'نومة')):
        assert has(b, r, s), (b, r)
    assert any(x.startswith('دیوانِ اعشی') for x in shir('خمر')), 'دیوان‌ها در shir'
    assert gharib('الصمد')['majaz'] and gharib('الصمد')['farra']
    import gardiner; assert any(h == 'srḫ' for *_, h, _ in gardiner.arabic('صرح'))
    assert ps2ar('ḏbḥ') == 'ذبح' and ps2ar('šlm') == 'سلم' and ps2ar('raḥim-') == 'رحم' and ps2ar('kpr') == 'كفر'
    assert any('sacrifice' in x for x in sem('ذبح')) and any('womb' in x for x in sem('رحم')) and loan('قسيس')
    for h in 'ب ل و إن أن ما من لو لعل حتى قد لا'.split():
        for b in ('jana', 'mughni'): assert len(harf(b, h)) > 300, (b, h, len(harf(b, h)))
    print('ok')
def fetch():
    import urllib.request as R, urllib.parse as P, urllib.error as E
    def get(u): return R.urlopen(R.Request(u, headers={'User-Agent': 'Mozilla/5.0 research-script'}), timeout=120).read()
    def api(**k):
        u = 'https://en.wiktionary.org/w/api.php?' + P.urlencode({**k, 'format': 'json', 'formatversion': 2, 'maxlag': 5})
        for _ in range(6):
            time.sleep(3)   # ویکی‌واژه درخواستِ تند را با 429 پس می‌زند
            try:
                d = json.loads(get(u))
                if 'error' not in d: return d
                w = 10
            except E.HTTPError as e:
                if e.code != 429: raise
                w = int(e.headers.get('Retry-After') or 60)
            except (E.URLError, TimeoutError): w = 20
            time.sleep(min(w, 300))
        sys.exit('ویکی‌واژه پاسخ نداد؛ بعداً دوباره')
    def cat(c):
        o, k = [], {}
        while True:
            d = api(action='query', list='categorymembers', cmtitle='Category:' + c, cmlimit=500, cmtype='page', **k); o += [x['title'] for x in d['query']['categorymembers']]
            if 'continue' not in d: return o
            k = d['continue']
    def texts(ts):
        o = {}
        for i in range(0, len(ts), 20):
            d = api(action='query', prop='revisions', rvprop='content', rvslots='main', titles='|'.join(ts[i:i+20]))
            for p in d['query']['pages']:
                if 'revisions' in p: o[p['title']] = p['revisions'][0]['slots']['main']['content']
        return o
    os.makedirs(D, exist_ok=True)
    for b, (_, u) in BOOKS.items():
        if not os.path.exists(D + b + '.txt'): open(D + b + '.txt', 'wb').write(get(OI + u)); print(b)
    os.makedirs(D + 'oi', exist_ok=True)
    for b, (_, u, _) in OIX.items():   # اگر GitHub از این دستگاه کند بود: لینک‌ها در oi/links.txt، دستی بگیر و در oi/ بگذار
        if not os.path.exists(path(b)): open(path(b), 'wb').write(get(OI + u)); print(b)
    if not os.path.exists(D + 'semitic-zenodo.csv'): open(D + 'semitic-zenodo.csv', 'wb').write(get(CSV_URL))
    lem = {key(m[1]) for l in open(ROOT + '/method/fix/morphology.txt', encoding='utf8') if (m := re.search(r'LEM:([^|\s]+)', l))}
    src = {}
    for c in LOAN_FROM:
        for t in cat('Arabic terms borrowed from ' + c):
            if key(t) in lem or key(re.sub('^ال', '', t)) in lem: src.setdefault(t, []).append(c)
    loans = {}
    for t, s in texts(list(src)).items():
        a = re.split(r'\n==[^=]+==\n', '\n' + s.split('==Arabic==', 1)[1])[0] if '==Arabic==' in s else ''
        loans[t] = {'from': src[t], 'ety': re.findall(r'===+Etymology[^=]*===+\n(.*?)(?=\n==)', a, re.S), 'gloss': re.findall(r'^# (.*)', a, re.M)[:4]}
    k = texts(['Appendix:Proto-Semitic stems'])['Appendix:Proto-Semitic stems'].split('==Comparisons==')[0]
    kog = []
    for m in re.finditer(r'^\| (.*?) ?\|\| ?(.*?) ?\|\|', k, re.M):
        kog.append((re.sub(r'\{\{l\|sem-pro\|([^{}|]*)\|?([^{}]*)\}\}', lambda x: x[2] or x[1], m[1]), re.sub(r'[\[\]]', '', m[2])))
    json.dump({'sem': texts([t for t in cat('Proto-Semitic lemmas') + cat('Proto-Semitic roots') if 'Semitic/' in t]), 'loan': loans, 'kogan': kog},
              open(D + 'wiktionary.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
    print('wiktionary:', len(loans), 'loan,', len(kog), 'kogan')

def show(b, r, n=2600):
    x, ap = entry(b, r); print(f'\n## {label(b)}')
    if not x: print('مدخل ندارد')
    for h, t in x: print(f'[{ap}{h}]\n' + flag(t[:n]) + (f'\n… (+{len(t)-n} نویسه؛ --full)' if len(t) > n else ''))
def main(a):
    full = '--full' in a; a = [x for x in a if x != '--full']; n = 10**9 if full else 2600
    if not a: return print(__doc__)
    c = a[0]
    if c in ('test', 'fetch', 'cover'): return globals()[c]()
    if c in ('maqayis', 'ayn', 'raghib', *DICTS): return show(c, a[1], n)
    if c == 'kutub':
        for b in DICTS: show(b, a[1], 10**9 if full else 900)
        return
    if c == 'gharib': return show_gharib(a[1], 10**6 if full else 4)
    if c == 'lane': return show_lane(a[1], n)
    if c == 'shir': return show_shir(a[1], 10**6 if full else 12)
    if c == 'kitabe': return show_kitabe(a[1], 10**6 if full else 20)
    if c == 'misri': return show_misri(a[1], 10**6 if full else 30)
    if c == 'harf':
        for b in ('jana', 'mughni'):
            t = harf(b, a[1]); print(f'\n## {BOOKS[b][0]}: {a[1]} ({len(t)} نویسه)')
            if not t: print(f'بخشِ جدا پیدا نشد؛ شاید درونِ بخشِ همسایه باشد: grep در method/ext/lugha/{b}.txt'); continue
            print(flag(t) if full else t[:700] + '\n— سرشماریِ معناها (خودکار؛ ناقص تواند بود) —\n' + '\n'.join('• ' + s for s in senses(t)[:45]))
        return
    if c == 'farq':
        L, on, hit = raw('furuq'), False, 0
        for l in L:
            if l.startswith('### '): on = any(nh(w) in (nh(a[1]), nh('ال' + a[1]), nh('وال' + a[1])) for w in re.findall('[ء-ي]+', l)); hit += on; print('\n## ' + l[6:]) if on else None
            elif on and not l.startswith('# PageV'): print(clean([l]))
        return None if hit else print('سرفصلی ندارد')
    r = a[1] if c in ('sem', 'loan') else c
    if c not in ('sem', 'loan'): show('maqayis', r, n); show('ayn', r, n); show_lane(r, min(n, 1500)); show_shir(r); show_kitabe(r); show_misri(r)
    if c != 'loan': show_sem(r)
    if c != 'sem':
        print('\n## وام‌واژه (بیرون از قرآن؛ ادعای ویکی‌واژه)')
        for t, v in loan(r): print(t, '←', '، '.join(v['from']), '|', wikitext(' '.join(v['ety'])))
        if not loan(r): print('ادعایی نیست (واژه را هم امتحان کن، نه فقط ریشه)')
    if c not in ('sem', 'loan'): show('raghib', r, n)
if __name__ == '__main__': main(sys.argv[1:])
