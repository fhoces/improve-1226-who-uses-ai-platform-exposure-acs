"""Person-year panel from the pulled API files (frozen points 1, 2, 5). Usage:
python3 code/build_panel.py <acs folder> <exposure folder> <derived folder> [esr=1236|126] [years=all|2018on]
Writes <derived>/panel_<tag>.npz (person level) and occ_<tag>.tsv (occupation codes and the 2010->2018 map)."""
import sys, os, gzip, json, glob
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from crosswalk import code10_to_18
import exposure as ex

def read(fn):
    with gzip.open(fn) as f:
        rows = json.load(f)
    h = rows[0]
    return h, rows[1:]

def main(acsdir, expdir, outdir, esr="1236", years="all"):
    keep_esr = {"1236": {"1", "2", "3", "6"}, "126": {"1", "2", "6"}}[esr]
    files = sorted(glob.glob(os.path.join(acsdir, "acs1_*_*.json.gz")))
    if len(files) != 9 * 51:
        sys.exit(f"STOP: expected 459 API files, found {len(files)}")
    # code lists from the data
    codes = {}
    for fn in files:
        y = int(os.path.basename(fn).split("_")[1])
        h, rows = read(fn)
        i = h.index("SOCP")
        codes.setdefault(y >= 2018, set()).update(r[i] for r in rows if r[i] and r[i] not in ("N", "-1"))
    acs18, acs10 = codes[True], codes[False]
    expo, _ = ex.build(expdir)
    m = code10_to_18(acs10, acs18, os.path.join(expdir, ex.MATCHES), set(expo.index))
    occs = sorted(acs18)
    oi = {c: k for k, c in enumerate(occs)}
    cols = {k: [] for k in ["year", "state", "occ", "emp", "female", "married", "hs", "sc", "ba", "age", "noc", "w"]}
    drops = {"esr": 0, "nosoc": 0, "unmapped": 0, "pre2018": 0}
    for fn in files:
        y = int(os.path.basename(fn).split("_")[1])
        if years == "2018on" and y < 2018:
            continue
        h, rows = read(fn)
        ix = {k: h.index(k) for k in ["SOCP", "ESR", "AGEP", "SEX", "MAR", "SCHL", "NOC", "PWGTP", "state"]}
        for r in rows:
            if r[ix["ESR"]] not in keep_esr:
                drops["esr"] += 1; continue
            s = r[ix["SOCP"]]
            if not s or s in ("N", "-1"):
                drops["nosoc"] += 1; continue
            if y < 2018:
                s = m.get(s)
                if s is None:
                    drops["unmapped"] += 1; continue
            schl = int(r[ix["SCHL"]] or 0)
            noc = int(r[ix["NOC"]] or 0)
            cols["year"].append(y); cols["state"].append(int(r[ix["state"]])); cols["occ"].append(oi[s])
            cols["emp"].append(r[ix["ESR"]] in ("1", "2")); cols["female"].append(r[ix["SEX"]] == "2")
            cols["married"].append(r[ix["MAR"]] == "1"); cols["hs"].append(16 <= schl <= 17)
            cols["sc"].append(18 <= schl <= 20); cols["ba"].append(21 <= schl <= 24)
            cols["age"].append(int(r[ix["AGEP"]])); cols["noc"].append(max(noc, 0)); cols["w"].append(int(r[ix["PWGTP"]]))
    tag = f"esr{esr}_{years}"
    arr = {k: np.asarray(v, dtype=np.int32 if k in ("w", "year", "occ") else np.int8) for k, v in cols.items()}
    np.savez_compressed(os.path.join(outdir, f"panel_{tag}.npz"), **arr)
    with open(os.path.join(outdir, f"occ_{tag}.tsv"), "w") as f:
        f.write("index\tacs_code\n")
        for c in occs:
            f.write(f"{oi[c]}\t{c}\n")
    with open(os.path.join(outdir, f"map10to18_{tag}.tsv"), "w") as f:
        f.write("acs2010\tacs2018\n")
        for a in sorted(m):
            f.write(f"{a}\t{m[a] or ''}\n")
    print(tag, "rows", len(arr["w"]), "drops", drops, "acs18 codes", len(acs18), "acs10 codes", len(acs10),
          "acs10 unmapped", sum(v is None for v in m.values()), "acs10 same code", sum(k == v for k, v in m.items()))

if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1], a[2], *(a[3:]))
