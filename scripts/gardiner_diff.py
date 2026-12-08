"""Compare transliteration (italic) tokens of two independent readings: pages/ vs pages2/.

  python3 scripts/gardiner_diff.py [NNN ...]
Prints, per page, each aligned token pair that differs (only where the skeleton
without diacritics matches, i.e. same word read with different marks), plus a
count of unaligned tokens. Settling a disagreement = look at the pixels.
"""
import difflib, re, sys, unicodedata
from pathlib import Path

G = Path(__file__).resolve().parent.parent / "method/ext/gardiner"


def toks(t):
    out = []
    for m in re.finditer(r"\*([^*\n]+)\*", t):
        out += [unicodedata.normalize("NFC", w) for w in re.findall(r"[^\s,;:()\[\]‘’'?!=]+", m.group(1)) if w.strip(".")]
    return [w.strip(".") for w in out]


def skel(w):
    s = unicodedata.normalize("NFKD", w)
    return "".join(c for c in s if not unicodedata.combining(c)).replace("ꜣ", "A").replace("ꜥ", "E").lower()


def diff(n):
    a, b = (G / f"pages/{n}.md"), (G / f"pages2/{n}.md")
    if not (a.exists() and b.exists()):
        return None
    x, y = toks(a.read_text()), toks(b.read_text())
    sm = difflib.SequenceMatcher(None, [skel(w) for w in x], [skel(w) for w in y], autojunk=False)
    pairs, loose = [], 0
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            pairs += [(x[i], y[j]) for i, j in zip(range(i1, i2), range(j1, j2)) if x[i] != y[j]]
        else:
            loose += max(i2 - i1, j2 - j1)
    return len(x), pairs, loose


if __name__ == "__main__":
    ns = sys.argv[1:] or sorted(p.stem for p in (G / "pages2").glob("*.md") if p.stem not in ("500", "501"))
    tot = dis = 0
    for n in ns:
        r = diff(n)
        if not r:
            continue
        k, pairs, loose = r
        tot += k; dis += len(pairs)
        if pairs or loose:
            print(f"{n}: {len(pairs)} diacritic disagreements / {k} tokens; {loose} unaligned")
            for p in pairs:
                print(f"    pages: {p[0]:<16} pages2: {p[1]}")
    print(f"TOTAL {dis} disagreements over {tot} tokens")
