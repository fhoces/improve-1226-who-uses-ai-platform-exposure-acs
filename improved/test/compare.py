"""Compare the main run with the printed targets by the frozen rule (log/frozen.txt point 4). Usage: compare.py <out folder>"""
import sys, os
import pandas as pd
out = sys.argv[1]
T = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "targets.tsv"), sep="\t")
d = pd.read_csv(os.path.join(out, "coefficients.tsv"), sep="\t")
d = d[d.run == "main"].set_index("variant")
lines = []
a = d.beta100.abs(); ratio = a.max() / a.min()
band = abs(ratio - 1.9) <= 0.04 * 1.9
rounds = 1.85 <= ratio < 1.95
lines.append(f"{'passed' if band and rounds else 'FAILED'}\tMAIN ratio max|b|/min|b| over the seven built\tours {ratio:.4f}\tprinted 1.9\t"
             f"band {'in' if band else 'out'}, rounds to 1.9 {'yes' if rounds else 'no'}")
lines.append(f"info\tlargest |b|: ours {a.idxmax()}, printed E_claude_W5; smallest |b|: ours {a.idxmin()}, printed C_claude_W1")
for _, t in T[T.what != "ratio"].iterrows():
    b = d.beta100[t.what]; p = float(t.printed)
    ok = (b * p > 0) and abs(b - p) <= 0.04 * abs(p)
    lines.append(f"{'passed' if ok else 'FAILED'}\tside: {t.what}\tours {b:.4f} (se {d.se100[t.what]:.4f}, N {d.n[t.what]})\tprinted {p}")
open(os.path.join(out, "checks.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
