"""Run everything. Usage: python3 code/run_all.py <data folder> <out folder>
<data folder> holds acs/ (459 API files from pull_acs.py) and exposure/ (the public exposure files, inputs/SOURCES.tsv).
Derived files go to <data folder>/derived/. Results: <out>/coefficients.tsv, <out>/main.txt, <out>/choices.tsv; then
test/compare.py writes <out>/checks.txt against the printed targets."""
import sys, os, glob, subprocess
import numpy as np
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import exposure as ex, build_panel
from crosswalk import cover_map, acs_value
from regress import estimate

SHARES = ["C_claude_W1", "D_claude_W3", "E_claude_W5", "F_api_W3", "G_api_W5"]
ORDER = ["A_composite", "C_claude_W1", "D_claude_W3", "E_claude_W5", "F_api_W3", "G_api_W5", "H_copilot"]

def variants_by_occ(soc_table, occs, how_all=None):
    out = {}
    for v in ORDER:
        vals = soc_table[v].dropna().to_dict()
        cmap = cover_map(set(occs), set(vals))
        how = how_all or ("sum" if v in SHARES else "mean")
        byacs = acs_value(vals, cmap, how)
        out[v] = np.array([byacs.get(c, np.nan) for c in occs])
    return out

def run(data, out, tag_esr, tag_years, label, how_all=None, full_share=False, zmode="person"):
    der = os.path.join(data, "derived")
    tag = f"esr{tag_esr}_{tag_years}"
    if not os.path.exists(os.path.join(der, f"panel_{tag}.npz")):
        build_panel.main(os.path.join(data, "acs"), os.path.join(data, "exposure"), der, tag_esr, tag_years)
    P = dict(np.load(os.path.join(der, f"panel_{tag}.npz")))
    occs = [l.split("\t")[1].strip() for l in open(os.path.join(der, f"occ_{tag}.tsv")).readlines()[1:]]
    soc, rep = ex.build(os.path.join(data, "exposure"), full_share=full_share)
    V = variants_by_occ(soc, occs, how_all)
    res = estimate(P, V, zmode=zmode)
    rows = []
    for v in ORDER:
        r = res[v]
        rows.append(dict(run=label, variant=v, beta100=r["beta100"], se100=r["se100"], n=r["n"],
                         occupations=int(np.sum(~np.isnan(V[v]))), z_mean=r["zmean"], z_sd=r["zsd"]))
    d = pd.DataFrame(rows)
    a = d.beta100.abs()
    ratio = a.max() / a.min()
    summ = (f"{label}\tratio {ratio:.4f}\tmax {d.variant[a.idxmax()]} {d.beta100[a.idxmax()]:.4f}\t"
            f"min {d.variant[a.idxmin()]} {d.beta100[a.idxmin()]:.4f}\tpersons {len(P['w'])}\t"
            f"employed share (weighted) {np.average(P['emp'], weights=P['w']):.4f}")
    return d, summ, rep

def main(data, out):
    need = [os.path.join(data, "exposure", f) for f in list(ex.AEI.values()) + [ex.MATCHES, ex.COMPOSITE, ex.COPILOT]]
    miss = [f for f in need if not os.path.exists(f)]
    nacs = len(glob.glob(os.path.join(data, "acs", "acs1_*_*.json.gz")))
    if miss or nacs != 459:
        sys.exit(f"STOP: missing inputs: {[os.path.basename(f) for f in miss]}; API files {nacs} of 459")
    os.makedirs(out, exist_ok=True); os.makedirs(os.path.join(data, "derived"), exist_ok=True)
    runs = [("main", "1236", "all", {}),
            ("runner-up: 2018-2024 only", "1236", "2018on", {}),
            ("runner-up: averages for all measures", "1236", "all", {"how_all": "mean"}),
            ("runner-up: full task share to each occupation", "1236", "all", {"full_share": True}),
            ("runner-up: unemployed left out (ESR 1, 2, 6)", "126", "all", {}),
            ("runner-up: employment-weighted z-score", "1236", "all", {"zmode": "employed"})]
    only = os.environ.get("RUNS")
    allrows, summ = [], []
    for k, (label, e, y, kw) in enumerate(runs):
        if only and str(k) not in only.split(","):
            continue
        d, s, rep = run(data, out, e, y, label, **kw)
        allrows.append(d); summ.append(s); print(s, flush=True)
        if k == 0:
            with open(os.path.join(out, "exposure-linkage.txt"), "w") as f:
                f.write("\n".join(rep) + "\n")
    pd.concat(allrows).to_csv(os.path.join(out, "coefficients.tsv"), sep="\t", index=False, float_format="%.6f")
    with open(os.path.join(out, "main.txt"), "w") as f:
        f.write("\n".join(summ) + "\n")
    subprocess.run([sys.executable, "-I", os.path.join(HERE, "..", "test", "compare.py"), out], check=False)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
