"""Apply adjudicated verdicts to pages/ at the exact token position.

  python3 scripts/gardiner_apply.py VERDICTS_FILE
Verdict lines: `NNN | A | B | VERDICT: <A|B|other: X|undecidable> | note`, in the same
order as gardiner_disputes.py produced them (per page, in diff order).
A = keep pages/; B = take pages2/; other: X = write X; undecidable = ⟦?A⟧.
Appends a log line to method/ext/gardiner/issues.md.
"""
import difflib, re, sys, unicodedata
from collections import defaultdict
sys.path.insert(0, __import__("os").path.dirname(__file__))
from gardiner_diff import skel, G


def spans(t):
    out = []
    for m in re.finditer(r"\*([^*\n]+)\*", t):
        for w in re.finditer(r"[^\s,;:()\[\]‘’'?!=]+", m.group(1)):
            s = w.group(0); s2 = s.strip(".")
            if not s2:
                continue
            a = m.start(1) + w.start() + len(s) - len(s.lstrip("."))
            out.append((a, a + len(s2), unicodedata.normalize("NFC", s2)))
    return out


verd = defaultdict(list)
for l in open(sys.argv[1]):
    p = [x.strip() for x in l.split("|")]
    if len(p) < 4 or not re.fullmatch(r"\d{3}", p[0]):
        continue
    v = re.sub(r"^VERDICT:\s*", "", p[3])
    verd[p[0]].append((p[1], p[2], v))

log, skipped = [], []
for n, vs in sorted(verd.items()):
    pf = G / f"pages/{n}.md"; t = pf.read_text()
    x = spans(t); y = [s[2] for s in spans((G / f"pages2/{n}.md").read_text())]
    sm = difflib.SequenceMatcher(None, [skel(s[2]) for s in x], [skel(w) for w in y], autojunk=False)
    dis = [(x[i], y[j]) for op, i1, i2, j1, j2 in sm.get_opcodes() if op == "equal"
           for i, j in zip(range(i1, i2), range(j1, j2)) if x[i][2] != y[j]]
    if len(dis) != len(vs):
        skipped.append(f"{n} (diff {len(dis)} ≠ verdicts {len(vs)})"); continue
    ed = []
    for (sp, b), (va, vb, v) in zip(dis, vs):
        if sp[2] != va:
            skipped.append(f"{n} {va} (order mismatch)"); continue
        new = b if v == "B" else v.split(":", 1)[1].strip() if v.startswith("other") else f"⟦?{va}⟧" if v.startswith("undecid") else None
        if new:
            ed.append((sp[0], sp[1], new)); log.append(f"{n}: {va}→{new}")
    for s, e, b in sorted(ed, reverse=True):
        t = t[:s] + b + t[e:]
    pf.write_text(t)
print(len(log), "applied;", "skipped:", skipped or "none")
with open(G / "issues.md", "a") as f:
    f.write(f"- داوری از {sys.argv[1].split('/')[-1]}: {len(log)} اصلاح اعمال شد"
            + (f"؛ رد شده: {', '.join(skipped)}" if skipped else "") + ".\n")
