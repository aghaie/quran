"""آیا پیوندهای درونیِ قرآن از یک متنِ عربیِ هم‌دوره ویژه‌ترند؟ (مقایسه با بخاری)

هر دو متن به یک شیوه پردازش می‌شوند (بی‌اعراب، بی «ال»/«و»/«ف»/«ب»/«ل» چسبیده، بی واژه‌های ≤۲ حرف)، چون حدیث صرفِ QAC ندارد.
از هر حدیث فقط «متن» می‌ماند، نه سندِ راویان (نام‌ها پیوندِ دروغین می‌سازند).
از بخاری نمونه‌ای هم‌اندازه با قرآن برداشته می‌شود: همان شمارِ واحد، با همان توزیعِ طول (هر آیه ↔ تکه‌ای از حدیث با همان شمارِ واژه).
ریشهٔ هر سنجه: «پیوندِ کمیاب» = دو واحد که عبارتی ≥ L واژه‌ای مشترک دارند که در ≤ ۱۲ واحد آمده.
  python3 scripts/compare.py          جدولِ مقایسه
  python3 scripts/compare.py test
"""
import collections, json, random, re, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
DIAC = re.compile(r'[ؐ-ًؚ-ٰٟۖ-ۭـ]')
PUNCT = re.compile(r'[^ء-ي\s]')


def norm(t):
    t = DIAC.sub('', t); t = PUNCT.sub(' ', t)
    t = re.sub('[أإآٱ]', 'ا', t).replace('ة', 'ه').replace('ى', 'ي')
    out = []
    for w in t.split():
        w = re.sub(r'^(و|ف)?(ب|ل|ك)?(ال)?', '', w) or w
        if len(w) > 2: out.append(w)
    return out


def matn(ar):
    """متنِ حدیث بی سند: پس از نخستین گیومهٔ گفتار، یا پس از آخرین «عن فلان» در ۲۵۰ نویسهٔ اول."""
    ar = re.sub(r'\{[^}]*\}', ' ', ar)   # آیه‌های نقل‌شده در حدیث، پیوندِ قرآنی می‌سازند
    i = ar.find('"')
    if i > 0: return ar[i:]
    cut = 0
    for m in re.finditer(r'(عَنْ|أَنَّ|قَالَ)\s', ar[:400]): cut = m.end()
    return ar[cut:]


def quran_units():
    return [norm(l.split('|', 2)[2]) for l in open(R / 'method/fix/quran.txt', encoding='utf-8')]


def hadith_units(lengths, seed=1202):
    H = json.load(open(R / 'method/ext/hadith/bukhari.json'))['hadiths']
    stream = []
    for h in H: stream += norm(matn(h['arabic']))
    random.seed(seed)
    lens = lengths[:]; random.shuffle(lens)
    out, i = [], 0
    for n in lens:
        if i + n > len(stream): break
        out.append(stream[i:i + n]); i += n
    return out, len(stream)


def rare_phrase_links(U, L, maxdf=12):
    grams = collections.defaultdict(set)
    for k, seq in enumerate(U):
        for j in range(len(seq) - L + 1): grams[tuple(seq[j:j + L])].add(k)
    pairs = set()
    for ks in grams.values():
        if 2 <= len(ks) <= maxdf:
            ks = sorted(ks)
            for i, a in enumerate(ks):
                for b in ks[i + 1:]: pairs.add((a, b))
    return pairs


def far(pairs, gap=20):
    """پیوندهایی که دو سرش دور از هم‌اند (نه تکرارِ پیاپیِ همان بند)."""
    return {p for p in pairs if p[1] - p[0] > gap}


def test():
    assert norm('وَالْكِتَابِ') == ['كتاب'], norm('وَالْكِتَابِ')
    U = [['ا', 'ب', 'ج'], ['x'], ['ا', 'ب', 'ج'], ['y']]
    assert rare_phrase_links(U, 3) == {(0, 2)}
    assert far({(0, 2), (0, 30)}) == {(0, 30)}
    print('ok')


def main():
    if sys.argv[1:] == ['test']: return test()
    Qu = quran_units()
    lens = [len(x) for x in Qu]
    Hu, hn = hadith_units(lens)
    print(f'قرآن: {len(Qu)} واحد، {sum(lens)} واژه · بخاری (متن بی سند): {hn} واژه، نمونه: {len(Hu)} واحد، {sum(map(len, Hu))} واژه')
    print('| طولِ عبارت | قرآن: همهٔ پیوندها | بخاری: همه | قرآن: دور (>۲۰ واحد) | بخاری: دور |')
    print('|---|---|---|---|---|')
    for L in (3, 4, 5, 6):
        q, h = rare_phrase_links(Qu, L), rare_phrase_links(Hu, L)
        print(f'| {L} | {len(q)} | {len(h)} | {len(far(q))} | {len(far(h))} |')


if __name__ == '__main__':
    main()
