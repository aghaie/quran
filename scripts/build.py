"""kb/entries/*.jsonl → نمایه‌های kb/: catalog، topics/*، verses، terms، series. اجرا: python3 build.py"""
import json, re, collections
from pathlib import Path

KB = Path(__file__).resolve().parent.parent / 'kb'
SURAH = ('الفاتحة البقرة آل‌عمران النساء المائدة الأنعام الأعراف الأنفال التوبة یونس هود یوسف الرعد إبراهیم الحجر النحل الإسراء الکهف مریم طه '
         'الأنبیاء الحج المؤمنون النور الفرقان الشعراء النمل القصص العنکبوت الروم لقمان السجدة الأحزاب سبأ فاطر یس الصافات ص الزمر غافر '
         'فصلت الشوری الزخرف الدخان الجاثیة الأحقاف محمد الفتح الحجرات ق الذاریات الطور النجم القمر الرحمن الواقعة الحدید المجادلة الحشر '
         'الممتحنة الصف الجمعة المنافقون التغابن الطلاق التحریم الملک القلم الحاقة المعارج نوح الجن المزمل المدثر القیامة الإنسان المرسلات '
         'النبأ النازعات عبس التکویر الانفطار المطففین الانشقاق البروج الطارق الأعلی الغاشیة الفجر البلد الشمس اللیل الضحی الشرح التین '
         'العلق القدر البینة الزلزلة العادیات القارعة التکاثر العصر الهمزة الفیل قریش الماعون الکوثر الکافرون النصر المسد الإخلاص الفلق الناس').split()
TOPIC = {
    'methodology': 'روش‌شناسی خوانش قرآن', 'tafsir-critique': 'نقد تفسیر و ترجمهٔ سنتی', 'hadith': 'حدیث و روایات',
    'scriptures': 'تورات، انجیل و کتب پیشین', 'language': 'زبان، لسان و ریشه‌شناسی', 'dhikr': 'ذکر',
    'quran-nature': 'ماهیت قرآن', 'prophets': 'رسول، نبی و اُمّی', 'satan': 'ابلیس و شیطان', 'afterlife': 'آخرت، بهشت و جهنم',
    'story-yusuf': 'داستان یوسف', 'story-musa': 'داستان موسی', 'story-maryam-isa': 'مریم و عیسی', 'story-khidr': 'داستان «خضر»',
    'story-saba': 'سلیمان و ملکهٔ سبا', 'story-adam-sons': 'پسران آدم', 'story-cow': 'داستان گاو', 'stories-other': 'داستان‌های دیگر',
    'laylat-qadr': 'شب قدر', 'fasting': 'روزه و رمضان', 'sadaqa': 'صدقه و انفاق', 'dua': 'دعا', 'celebrations': 'عیدها و جشن‌ها',
    'self-development': 'خودسازی و تقوا', 'harmful-beliefs': 'باورهای آسیب‌زننده', 'channel-meta': 'دربارهٔ کانال و اطلاعیه‌ها'}

A = [json.loads(l) for f in sorted((KB / 'entries').glob('[0-9][0-9].jsonl')) for l in f.read_text().splitlines() if l.strip()]
P = {p['id']: p for f in sorted((KB / 'entries').glob('*.posts.jsonl')) for l in f.read_text().splitlines() if l.strip() for p in [json.loads(l)]}
A.sort(key=lambda a: min(a['ids']))
ref = lambda a: '، '.join(f'#{i}' for i in a['ids'])
head = lambda a: f"{a['series']} {a.get('no','')}".strip() + f" — {a['title']}"


def card(a):
    s = [f"### {head(a)}", f"پست‌ها: {ref(a)}" + (f" · آیه‌ها: {', '.join(a['verses'])}" if a.get('verses') else ''), '', a['summary']]
    s += [f"- {c}" for c in a.get('claims', [])]
    if a.get('terms'):
        s.append('واژه‌ها: ' + '؛ '.join(f"**{t['w']}**: {t['m']}" for t in a['terms']))
    return '\n'.join(s) + '\n'


def write(name, title, body):
    p = KB / name; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(f'# {title}\n\n{body}\n', encoding='utf-8')


# کاتالوگ کامل به ترتیب زمان
write('catalog.md', f'فهرست همهٔ مقاله‌ها ({len(A)} مقاله)', '\n'.join(card(a) for a in A))

# موضوع‌ها
by = collections.defaultdict(list)
for a in A:
    for t in a.get('topics') or ['new:بی‌موضوع']:
        by[t].append(a)
for t, items in by.items():
    write(f"topics/{t.replace(':', '-')}.md", TOPIC.get(t, t), f'{len(items)} مقاله\n\n' + '\n'.join(card(a) for a in items))

# آیه‌ها به ترتیب مصحف
def key(v):
    m = re.match(r'(\d+):(\d+)', v); return (int(m[1]), int(m[2])) if m else (999, 0)
art = {i: a for a in A for i in a['ids']}  # پست ← مقاله
vs = collections.defaultdict(set)
for a in A:
    for v in a.get('verses', []):
        vs[v.strip()].add(min(a['ids']))
for p in P.values():
    for v in p.get('verses', []):
        vs[v.strip()].add(p['id'])
lines = []
for v in sorted(vs, key=key):
    s = key(v)[0]; name = SURAH[s - 1] if 0 < s <= 114 else '?'
    lines.append(f"- **{v}** ({name}): " + '؛ '.join(f"#{i} {art[i]['title'] if i in art else ''}" for i in sorted(vs[v])))
write('verses.md', 'نمایهٔ آیه‌ها', '\n'.join(lines))

# واژه‌نامه
ts = collections.defaultdict(list)
for a in A:
    for t in a.get('terms', []):
        ts[t['w'].strip()].append((t['m'], min(a['ids'])))
write('terms.md', 'واژه‌نامه (معنای ادعاشده در کانال)',
      '\n'.join(f"- **{w}**: " + ' | '.join(f"{m} (#{i})" for m, i in v) for w, v in sorted(ts.items())))

# سری‌ها
ss = collections.defaultdict(list)
for a in A:
    ss[a['series']].append(a)
write('series.md', 'سری‌ها', '\n\n'.join(f"## {s} ({len(v)})\n" + '\n'.join(f"- {a.get('no','')} {a['title']} — {ref(a)}" for a in v) for s, v in ss.items()))

# پست‌به‌پست: ریزنکته‌ها، گروه‌شده زیر مقاله
pl = []
for a in A:
    pl.append(f"## {head(a)}")
    for i in a['ids']:
        p = P.get(i)
        if not p:
            continue
        pl.append(f"- **#{i}** {p['gist']}" + (f" [{', '.join(p['verses'])}]" if p.get('verses') else ''))
        pl += [f"  - {x}" for x in p.get('points', [])]
write('posts-index.md', 'ریزنکته‌های هر پست', '\n'.join(pl))

# topics/README
write('topics/README.md', 'موضوع‌ها', '\n'.join(f"- [{TOPIC.get(t, t)}]({t.replace(':', '-')}.md) — {len(v)}" for t, v in sorted(by.items(), key=lambda x: -len(x[1]))))

# سنجش پوشش
ids = [i for a in A for i in a['ids']]
posts = {json.loads(l)['id'] for l in open(Path(__file__).resolve().parent.parent / 'posts.jsonl')}
dup = [i for i, c in collections.Counter(ids).items() if c > 1]
print(f'لایهٔ پست: {len(P)}/{len(posts)}، کسری: {len(posts - set(P))}')
print(f'{len(A)} مقاله، {len(set(ids))}/{len(posts)} پست، کسری: {sorted(posts - set(ids))}، تکراری: {dup}، موضوع تازه: {[t for t in by if t not in TOPIC]}')
