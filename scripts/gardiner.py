"""Look up Gardiner's Egyptian Grammar (transcribed: method/ext/gardiner/pages/NNN.md).

  python3 scripts/gardiner.py A33          # sign-list entry for a Gardiner code
  python3 scripts/gardiner.py srḫ          # transliteration (exact, inside *…*) anywhere in the book
  python3 scripts/gardiner.py -t herdsman  # plain-text search
  python3 scripts/gardiner.py -a صرح       # Egyptian vocabulary words with corresponding consonants
Output: pdf page · printed page · line. Witness, not judge (method/ext/README.md).
"""
import re, sys, unicodedata
from pathlib import Path

P = Path(__file__).resolve().parent.parent / "method/ext/gardiner/pages"


def pages():
    for p in sorted(P.glob("*.md")):
        t = p.read_text()
        m = re.search(r"printed (\S+)", t.split("\n", 1)[0])
        yield p.stem, (m.group(1) if m else "-"), t


def sign(code):
    m = re.fullmatch(r"([A-Z][a-z]?)\s*(\d+\*?[a-z]?)", code)
    if not m:
        return False
    head = re.compile(rf"^\*\*\(?{m.group(1)} {re.escape(m.group(2))}\)?\*\*")
    found = False
    for n, pr, t in pages():
        lines = t.splitlines()
        for i, l in enumerate(lines):
            if head.match(l):
                found = True
                print(f"── pdf {n} · printed {pr}")
                for l2 in lines[i:]:
                    if l2 is not l and l2.startswith("**"):
                        break
                    print(l2)
    return found


def search(q, translit):
    pat = re.compile(rf"\*[^*\n]*(?<![^\s*(]){re.escape(q)}(?![^\s*·,;:.)])[^*\n]*\*") if translit else re.compile(re.escape(q), re.I)
    for n, pr, t in pages():
        for l in t.splitlines()[1:]:
            if pat.search(l):
                print(f"pdf {n} · printed {pr}: {l[:220]}")


# Arabic letter -> Egyptian transliteration letters (I = i͗). Usual correspondences, loose on purpose:
# a list of candidates to read, never a proof of kinship or loan. ح/خ/ه are allowed to cross
# (ḥ/ḫ/h) so near-misses like صرح ~ srḫ show up; read the printed letters.
AR = dict(zip("ءأإآابتثجحخدذرزسشصضطظعغفقكلمنهوي", ["ꜣIꜥ"] * 5 + ["bp", "tṯ", "ṯts", "gḏd", "ḥḫh", "ḫẖḥ", "dt", "ḏdz", "r", "zśs", "sśz",
    "šśs", "sśṯ", "dḏ", "tdṯ", "ḏd", "ꜥ", "ḫꜥg", "fp", "ḳkq", "kg", "rnꜣ", "m", "n", "hḥ", "w", "yIi"]))
WEAK = set("ءأإآاوي")


def skel(w):
    w = unicodedata.normalize("NFC", w).replace("i͗", "I").replace("I͗", "I")
    return re.sub(r"[·\-().’'‘]", "", w).lower().replace("i", "i")


def arabic(root):
    """Lines of the Egyptian-English vocabulary (pdf 585-640) whose word has the root's consonants in order
    (weak Arabic letters optional when 2+ strong ones; Egyptian -t/-w/-y ending allowed)."""
    root = re.sub(r"[^ء-ي]", "", root)
    strong = sum(c not in WEAK for c in root)
    parts = [f"[{AR[c]}]" + ("?" if c in WEAK and strong >= 2 else "") for c in root if c in AR]
    if len(root) == 3 and root[1] == root[2]:      # geminate (سبب): may be written once in Egyptian
        parts[2] += "?"
    pat = re.compile("".join(parts) + r"(?:t|w|y|wt|wy)?")
    out = []
    for n, pr, t in pages():
        if not "585" <= n <= "640":
            continue
        for l in t.splitlines()[1:]:
            l2 = re.sub(r"\*\(\*([^*]+)\*\)\*", r"(\1)", l)
            ws = [w for m in re.finditer(r"\*([^*\n]+)\*", l2) for w in m.group(1).split()]
            hit = [w for w in ws if any(len(s) > 1 and pat.fullmatch(s) for s in {skel(w), skel(re.sub(r"\([^)]*\)", "", w))})]
            if hit:
                i = max(0, l2.find("*" + hit[0]) - 60, l2.find(" " + hit[0]) - 60)
                out.append((n, pr, hit[0], ("…" if i else "") + l2[i:]))
    return out


def demo():
    assert any(h == "srḫ" for *_, h, _ in arabic("صرح")), "srḫ"
    assert any(h == "ḥḳꜣ" for *_, h, _ in arabic("حقل"))
    assert not arabic("ززز") and not any(len(h.strip("·")) < 2 for *_, h, _ in arabic("وكأ"))
    print("ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "test":
        demo()
    elif a[0] == "-a":
        for n, pr, h, l in arabic(" ".join(a[1:])):
            print(f"pdf {n} · printed {pr} · {h}: {l[:200]}")
    elif a[0] == "-t":
        search(" ".join(a[1:]), False)
    elif not sign(" ".join(a)):
        search(" ".join(a), True)
