"""Write disputes (pages/ vs pages2/ diacritic disagreements) for a page range to a file.
  python3 scripts/gardiner_disputes.py FROM TO OUT
"""
import sys
sys.path.insert(0, __import__('os').path.dirname(__file__))
from gardiner_diff import diff, G
a, b, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
lines = []
for n in range(a, b + 1):
    n = f"{n:03d}"; r = diff(n)
    if not r: continue
    t = (G / f"pages/{n}.md").read_text(); pos = 0
    for x, y in r[1]:
        i = t.find(x, pos); pos = i + 1 if i >= 0 else pos
        ctx = t[max(0, i - 80):i + len(x) + 60].replace("\n", " ") if i >= 0 else "?"
        lines.append(f"{n} | A: {x} | B: {y} | context (A): …{ctx}…")
open(G / out, "w").write("\n".join(lines) + "\n"); print(len(lines))
