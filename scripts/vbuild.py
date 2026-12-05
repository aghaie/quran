"""method/ventries/*.jsonl → method/*.md (آیه←ویدئو، واژه‌نامهٔ تکاملی، نظرهای تغییرکرده، هم‌هویتی‌ها، کاتالوگ تاریخی، قاعده‌های تازه).
هر ردیف به ویدئو و زمان ارجاع می‌دهد: `video-id [h:mm:ss]` ← youtube/transcripts/<id>.txt. اجرا: python3 vbuild.py
"""
import collections, glob, json, re
from pathlib import Path

M = Path(__file__).resolve().parent.parent / 'method'
V = {}
for f in sorted(glob.glob(str(M / 'ventries/*.jsonl'))) + sorted(glob.glob(str(M / 'ventries2/*.jsonl'))):  # ventries2 (با لایهٔ اسلاید) بعد از قدیمی می‌آید و جایش را می‌گیرد
    for l in open(f):
        if l.strip():
            x = json.loads(l); V[x['id']] = x
for i, r in json.load(open(M.parent / 'youtube/source.json')).items():  # کوتاه‌ویدئو = برشِ سخنرانیِ پیشین؛ تاریخِ سخن، نه تاریخِ انتشار (scripts/shortsrc.py)
    if i in V: V[i]['date'] = r['date']
idx = {}
for l in open(M.parent / 'youtube/videos.jsonl'):
    r = json.loads(l); idx[r['id']] = r
order = sorted(V.values(), key=lambda x: (x.get('date') or '', x['id']))
no = {x['id']: n for n, x in enumerate(order, 1)}
ref = lambda x, t='': f"`{x['id']}{' [' + t + ']' if t else ''}`"
short = lambda x: re.sub(r'\s+', ' ', (x.get('title') or ''))[:70]
d = lambda s: f"{s[:4]}-{s[4:6]}-{s[6:]}" if s and len(s) == 8 else (s or '?')


def vnorm(v):
    v = (v or '').strip(); sure = v.startswith('~') or '?' in v or v.endswith('~')
    m = re.search(r'(\d{1,3}):(\d{1,3})', v)
    return (int(m[1]), int(m[2]), sure) if m else None


def write(n, title, body):
    (M / n).write_text(f'# {title}\n\n' + body + '\n', encoding='utf-8')


# ۱) آیه ← ویدئوها (ترتیب مصحف؛ در هر آیه ترتیب تاریخ)
by = collections.defaultdict(list)
for x in order:
    for r in x['readings']:
        k = vnorm(r['v'])
        if k: by[(k[0], k[1])].append((x, r, k[2]))
out = ['ردیف‌های `~` یعنی شمارهٔ آیه در زیرنویس نیامده و از روی عبارت عربی حدس زده شده؛ پیش از استناد با مصحف بسنج.\n']
for (s, a), L in sorted(by.items()):
    out.append(f'## {s}:{a}')
    for x, r, g in L:
        out.append(f"- #{no[x['id']]} {d(x.get('date'))} {ref(x, r.get('t', ''))} {short(x)}{' (~)' if g else ''}\n  - {r['reading']}" + (f"\n  - سنت: {r['contra']}" if r.get('contra') else '') + (f"\n  - قاعده‌ها: {', '.join(r['rules'])}" if r.get('rules') else ''))
write('verses-videos.md', f'آیه ← خوانش‌های استاد در ویدئوها ({len(by)} آیه)', '\n'.join(out))

# ۲) واژه‌نامهٔ تکاملی
T = collections.defaultdict(list)
for x in order:
    for t in x['terms']:
        w = (t.get('w') or '').strip()
        if w: T[w].append((x, t))
out = []
for w, L in sorted(T.items(), key=lambda kv: -len(kv[1])):
    out.append(f"## {w}" + (f" ({L[0][1].get('tr', '')})" if L[0][1].get('tr') else '') + f" — {len(L)} ویدئو")
    for x, t in L:
        out.append(f"- {d(x.get('date'))} {ref(x, t.get('t', ''))}: {t['m']}")
write('lexicon.md', f'واژه‌نامهٔ تکاملی ({len(T)} واژه، هر معنا با تاریخ و ویدئو)', '\n'.join(out))

# ۳) نظرهای تغییرکرده
out = [f"- {d(x.get('date'))} {ref(x, r.get('t', ''))} {short(x)}\n  - {r['what']}" for x in order for r in x['revisions'] if r.get('what')]
write('revisions.md', f'جاهایی که استاد نظرش را عوض یا اصلاح کرده ({len(out)})', '\n'.join(out))

# ۴) هم‌هویتی‌ها
out = []
for x in order:
    for i in x['identities']:
        if i.get('a') and i.get('b'): out.append(f"- {i['a']} = {i['b']} — {d(x.get('date'))} {ref(x, i.get('t', ''))}")
write('identities.md', f'هم‌هویتی شخصیت‌ها ({len(out)})', '\n'.join(out))

# ۵) قاعده‌های تازه (کاندید برای افزودن به قاعده‌نامه)
out = [f"- **{r.get('name', '')}** — {d(x.get('date'))} {ref(x, r.get('t', ''))}\n  - {r.get('def', '')}" for x in order for r in x['new_rules']]
write('new-rules-raw.md', f'قاعده‌های تازه پیشنهادی ویدئوها، خام ({len(out)})', '\n'.join(out))

# ۶) استفادهٔ قاعده‌ها (R# → ویدئوها)
RU = collections.defaultdict(list)
for x in order:
    for r in x['rules_applied']:
        if r.get('r'): RU[r['r']].append((x, r))
out = []
for k, L in sorted(RU.items(), key=lambda kv: (int(re.sub(r'\D', '', kv[0]) or 0), kv[0])):
    out.append(f'## {k} — {len(L)} بار')
    out += [f"- {d(x.get('date'))} {ref(x, r.get('t', ''))}: {r.get('how', '')}" for x, r in L[:40]]
write('rule-usage.md', 'هر قاعده در کدام ویدئوها و چگونه به کار رفته (تا ۴۰ مورد)', '\n'.join(out))

# ۷) کاتالوگ تاریخی ویدئوها
out = []
for x in order:
    out.append(f"## #{no[x['id']]} {d(x.get('date'))} — {short(x)}\n`{x['id']}` · ادعای اصلی: {x['thesis']}")
    out += [f'- {c}' for c in x['claims']]
write('videos-catalog.md', f'کاتالوگ ویدئوها به ترتیب تاریخ ({len(order)})', '\n'.join(out))

print(f"ویدئو {len(V)} | آیه {len(by)} | واژه {len(T)} | نظر تغییرکرده {sum(len(x['revisions']) for x in V.values())} | هم‌هویتی {sum(len(x['identities']) for x in V.values())} | قاعدهٔ تازه {sum(len(x['new_rules']) for x in V.values())}")
