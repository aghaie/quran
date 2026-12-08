"""Cross-check vision transcriptions (method/ext/gardiner/pages/NNN.md) against tesseract (tess/NNN.txt).

Compares English word sequences only (hieroglyphs/transliteration are noise to tesseract).
Usage: python3 scripts/gardiner_check.py [NNN ...]   -> per-page score + suspected omissions/additions
       python3 scripts/gardiner_check.py --worst 40  -> lowest-scoring pages
"""
import difflib, re, sys, unicodedata
from collections import Counter
from pathlib import Path

G = Path(__file__).resolve().parent.parent / "method/ext/gardiner"
# vocabulary of "real" words: those tesseract and archive OCR agree on often enough
_vocab = None


def vocab():
    global _vocab
    if _vocab is None:
        _vocab = Counter(words((G / "archive-ocr.txt").read_text(errors="ignore")))
    return _vocab


def words(t):
    t = re.sub(r"<!--.*?-->|⟨[^⟩]*⟩|⟦[^⟧]*⟧|\[\d+\]", " ", t)
    t = unicodedata.normalize("NFKD", t)
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = t.replace("ꜣ", " ").replace("ꜥ", " ")
    t = re.sub(r"-\s*\n\s*", "", t)  # tesseract keeps line-end hyphens
    return [w for w in re.findall(r"[a-z]+", t.lower()) if len(w) >= 3]


def check(n):
    p, q = G / f"pages/{n}.md", G / f"tess/{n}.txt"
    if not p.exists() or not q.exists():
        return None
    a, b = words(p.read_text()), words(q.read_text(errors="ignore"))
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    V = vocab()
    miss, extra = [], []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op in ("delete", "replace"):
            extra += [w for w in a[i1:i2] if V[w] >= 3]
        if op in ("insert", "replace"):
            miss += [w for w in b[j1:j2] if V[w] >= 3]
    # a word tesseract read that the transcript lacks, and vice versa (ignore reorderings)
    ca, cb = Counter(a), Counter(b)
    miss = [w for w in dict.fromkeys(miss) if cb[w] > ca[w]]
    extra = [w for w in dict.fromkeys(extra) if ca[w] > cb[w]]
    return round(sm.ratio(), 3), len(a), len(b), miss, extra


def main():
    args = sys.argv[1:]
    worst = None
    if args[:1] == ["--worst"]:
        worst, args = int(args[1]), args[2:]
    pages = args or sorted(p.stem for p in (G / "pages").glob("*.md"))
    rows = [(n, check(n)) for n in pages]
    rows = [(n, r) for n, r in rows if r]
    if worst:
        rows = sorted(rows, key=lambda x: x[1][0])[:worst]
    for n, (ratio, la, lb, miss, extra) in rows:
        print(f"{n} ratio={ratio} words={la}/{lb}")
        if miss:
            print("   missing?", " ".join(miss[:40]))
        if extra:
            print("   extra?  ", " ".join(extra[:40]))


if __name__ == "__main__":
    main()
