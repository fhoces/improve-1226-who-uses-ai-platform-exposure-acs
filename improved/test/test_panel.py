"""Made-up API files shaped like the real ones (same header and order of columns, one file per state and year, sorted, codes
with X wildcards, both code bases, blanks), run through build_panel; checks the filters and the code map, and that a planted
wrong filter is caught. Usage: python3 -I test/test_panel.py <exposure folder> <scratch folder>"""
import sys, os, gzip, json
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "code"))
import build_panel
from pull_acs import YEARS, STATES

expdir, tmp = sys.argv[1], sys.argv[2]
acs, der = os.path.join(tmp, "acs"), os.path.join(tmp, "der")
os.makedirs(acs, exist_ok=True); os.makedirs(der, exist_ok=True)
rng = np.random.default_rng(3)
codes10 = ["151131", "15113X", "1110XX", "412031", "533030", "537062"]      # 2010-basis ACS codes (made-up mix)
codes18 = ["151251", "151252", "1110XX", "412031", "533030", "537062", "1191XX"]
H = ["SOCP", "ESR", "AGEP", "SEX", "MAR", "SCHL", "NOC", "PWGTP", "AGEP", "COW", "state"]
expect = 0
for y in YEARS:
    for s in STATES:
        rows = [H]
        for i in range(12):
            soc = rng.choice(codes18 if y >= 2018 else codes10)
            esr = str(rng.choice([1, 2, 3, 4, 6]))
            if i == 0: soc = ""                      # a blank occupation
            if soc and esr in ("1", "2", "3", "6"): expect += 1
            age = str(rng.integers(16, 65))
            rows.append([soc, esr, age, str(rng.integers(1, 3)), str(rng.integers(1, 6)), str(rng.integers(1, 25)),
                         str(rng.choice([-1, 0, 1, 2])), str(rng.integers(5, 300)), age, str(rng.integers(1, 6)), s])
        with gzip.open(os.path.join(acs, f"acs1_{y}_{s}.json.gz"), "wt") as f:
            json.dump(rows, f)
build_panel.main(acs, expdir, der, "1236", "all")
P = np.load(os.path.join(der, "panel_esr1236_all.npz"))
m = dict(l.rstrip("\n").split("\t") for l in open(os.path.join(der, "map10to18_esr1236_all.tsv")).readlines()[1:])
checks = []
def chk(name, ok, detail=""):
    checks.append(f"{'passed' if ok else 'FAILED'}\t{name}\t{detail}")
chk("rows kept = rows with an occupation and ESR 1, 2, 3 or 6 (armed forces and blanks out)", len(P["w"]) == expect, f"{len(P['w'])} vs {expect}")
chk("ages 16-64 only", P["age"].min() >= 16 and P["age"].max() <= 64, f"{P['age'].min()}-{P['age'].max()}")
chk("NOC N/A set to 0", P["noc"].min() >= 0)
chk("same code kept across bases", m.get("412031") == "412031" and m.get("1110XX") == "1110XX", str({k: m[k] for k in ['412031','1110XX']}))
chk("2010 code 151131 goes to a 2018 code of group 1512", m.get("151131", "").startswith("1512"), m.get("151131"))
n_all = len(P["w"])
build_panel.main(acs, expdir, der, "126", "all")
P2 = np.load(os.path.join(der, "panel_esr126_all.npz"))
chk("dropping the unemployed shrinks the sample (runner-up filter differs)", len(P2["w"]) < n_all, f"{len(P2['w'])} < {n_all}")
chk("employment share below 1 with the unemployed kept", P["emp"].mean() < 1)
print("\n".join(checks))
sys.exit(0 if all(c.startswith("passed") for c in checks) else 1)
