"""آیا مفسران این پیوند را دیده‌اند؟ در همهٔ تفسیرهای دانلودشده جست‌وجو می‌کند.

  python3 scripts/novelty.py 70:5 12:18            آیا در تفسیرِ ۷۰:۵ ارجاعی به ۱۲:۱۸ (متنش) هست، و برعکس؟
  python3 scripts/novelty.py 70:19 --word هلوع     آیا تفسیرِ ۷۰:۱۹ این واژه را دارد
  python3 scripts/novelty.py 70:1 70:25 70:36 54:8 …  چند جفت در یک اجرا (داده یک بار بار می‌شود؛ هر جفت ~۱۲ث صرفه)

روش: متنِ آیهٔ دیگر را به چند عبارتِ ۳-واژه‌ای (بی‌اعراب) می‌شکند و در تفسیرِ این آیه می‌جوید (و برعکس).
یافت نشدن = «در این تفسیرها نیامده»، نه «در هیچ تفسیری نیامده». فقط تفسیرهایی که در method/ext/tafsir هستند.
"""
import json, re, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
DIAC = re.compile(r'[ؐ-ًؚ-ٰٟۖ-ۭـ]')
def norm(t): return re.sub(r'\s+', ' ', re.sub('[أإآٱ]', 'ا', DIAC.sub('', t)).replace('ى', 'ي'))

def load():
    """T[آیه] = [(تفسیر، متن، آیه‌های بخش)]. تفسیرها یک متن را زیرِ همهٔ آیه‌های یک بخش (گاه کلِ سوره) تکرار کرده‌اند."""
    T = {}
    for f in sorted((R / 'method/ext/tafsir').glob('*.jsonl')):
        blk = {}
        for l in open(f):
            x = json.loads(l); blk.setdefault(x['text'], []).append(f"{x['s']}:{x['a']}")
        for text, keys in blk.items():
            t = norm(text)
            for k in keys: T.setdefault(k, []).append((f.stem, t, keys))
    return T

def quran():
    return {f'{s}:{a}': norm(t) for s, a, t in (l.rstrip('\n').split('|', 2) for l in open(R / 'method/fix/quran.txt'))}

def probes(text):
    text = text.replace('بسم الله الرحمن الرحيم', '')   # بسمله در آیهٔ نخست برخوردِ دروغین می‌سازد
    w = [x for x in text.split() if len(x) > 1 and x not in 'ۚۖۗ۞ۙۘ۩ۛۜ']
    return [' '.join(w[i:i + 3]) for i in range(0, max(1, len(w) - 2), 2)]

def common(Q, p, b, n=3):
    """عبارتی که در n آیهٔ دیگر هم هست («ما هذا إلا») نشانِ اشاره به b نیست."""
    return sum(p in v for k, v in Q.items() if k != b) >= n

def hit(T, Q, a, b):
    """برخوردِ دروغین کنار می‌رود: b در همان بخشِ تفسیر است، یا عبارت در آیه‌های خودِ بخش هم هست (عبارتِ مشترک).
    برچسبِ بخش بیش از یک آیه: «نام[n]» — یعنی تفسیرِ بخشی n‌آیه‌ای، نه خودِ این آیه."""
    out = []
    for name, t, keys in T.get(a, []):
        if b in keys: continue
        own = ' '.join(Q[k] for k in keys)
        found = [p for p in probes(Q[b]) if p in t and p not in own and not common(Q, p, b)] + ([b] if re.search(rf'\b{b.split(":")[0]}\s*[:/]\s*{b.split(":")[1]}\b', t) else [])
        if found: out.append((name + (f'[{len(keys)}]' if len(keys) > 1 else ''), found[:2]))
    return out

if __name__ == '__main__':
    T, Q = load(), quran()
    a = sys.argv[1]
    if '--word' in sys.argv:
        w = norm(sys.argv[sys.argv.index('--word') + 1])
        for name, t, _ in T.get(a, []): print(name, '✓' if w in t else '—')
    else:
        args = sys.argv[1:]
        print('تفسیرهای موجود:', len({n for v in T.values() for n, *_ in v}))
        for a, b in zip(args[::2], args[1::2]):
            for x, y in ((a, b), (b, a)):
                h = hit(T, Q, x, y)
                print(f'در تفسیرِ {x} اشاره به {y}:', h if h else 'نیامده')
