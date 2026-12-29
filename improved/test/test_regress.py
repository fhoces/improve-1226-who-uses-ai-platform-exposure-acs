"""Check the estimator against a direct dummy-variable regression (statsmodels) on a made-up panel, and check that planted
errors move the coefficient. Usage: python3 -I test/test_regress.py"""
import sys, os
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "code"))
from regress import estimate
import statsmodels.api as sm

rng = np.random.default_rng(7)
n, nocc = 30000, 25
years = np.array([2015, 2016, 2017, 2018, 2019, 2021, 2022, 2023, 2024])
P = {"year": np.sort(rng.choice(years, n)).astype(np.int32), "state": rng.choice([1, 2, 4, 5, 6, 8], n).astype(np.int8),
     "occ": rng.integers(0, nocc, n).astype(np.int32), "female": rng.integers(0, 2, n).astype(np.int8),
     "married": rng.integers(0, 2, n).astype(np.int8), "age": rng.integers(16, 65, n).astype(np.int8),
     "noc": rng.poisson(0.7, n).astype(np.int8), "w": rng.integers(1, 300, n).astype(np.int32)}
ed = rng.integers(0, 4, n)
P["hs"], P["sc"], P["ba"] = [(ed == k).astype(np.int8) for k in (1, 2, 3)]
E = rng.gamma(0.5, 1, nocc); E[3] = np.nan          # one occupation without a measure
post = P["year"] >= 2023
lat = 0.3 + 0.01 * P["occ"] - 0.02 * np.nan_to_num(E)[P["occ"]] * post + 0.05 * P["female"] + 0.004 * P["age"]
P["emp"] = (rng.random(n) < lat).astype(np.int8)

def direct(P, E):
    ok = ~np.isnan(E[P["occ"]])
    w = P["w"][ok].astype(float); Eo = E[P["occ"]][ok]
    mu = np.sum(w * Eo) / w.sum(); sd = np.sqrt(np.sum(w * (Eo - mu) ** 2) / w.sum())
    cols = [((Eo - mu) / sd) * post[ok]]
    for c in ["female", "married", "hs", "sc", "ba", "age", "noc"]:
        cols.append(P[c][ok].astype(float))
    cols.insert(7, P["age"][ok].astype(float) ** 2)
    for key in ["occ", "state", "year"]:
        for v in np.unique(P[key][ok])[1:]:
            cols.append((P[key][ok] == v).astype(float))
    X = sm.add_constant(np.column_stack(cols))
    m = sm.WLS(P["emp"][ok].astype(float), X, weights=w).fit(cov_type="cluster",
          cov_kwds={"groups": P["state"][ok], "use_correction": False})
    G = len(np.unique(P["state"][ok]))
    return 100 * m.params[1], 100 * np.sqrt(m.cov_params()[1, 1] * G / (G - 1))

ref_b, ref_se = direct(P, E)
r = estimate(P, {"v": E}, chunk=7000)["v"]
checks = []
def chk(name, ok, a, b):
    checks.append(f"{'passed' if ok else 'FAILED'}\t{name}\t{a:.6f}\t{b:.6f}")
chk("beta equals direct dummy regression", abs(r["beta100"] - ref_b) < 1e-6, r["beta100"], ref_b)
chk("clustered SE equals direct regression", abs(r["se100"] - ref_se) < 1e-6, r["se100"], ref_se)
# planted errors: each must move beta away from the reference
Pu = dict(P); Pu["w"] = np.ones(n, dtype=np.int32)
b = estimate(Pu, {"v": E})["v"]["beta100"];             chk("planted: unweighted is caught", abs(b - ref_b) > 1e-4, b, ref_b)
b = estimate(P, {"v": np.roll(E, 1)})["v"]["beta100"];  chk("planted: exposure on the wrong occupation is caught", abs(b - ref_b) > 1e-4, b, ref_b)
b = estimate(P, {"v": E}, zmode="none")["v"]["beta100"]; chk("planted: z-score skipped is caught", abs(b - ref_b) > 1e-4, b, ref_b)
Pa = {k: v[P["age"] <= 50] for k, v in P.items()}
b = estimate(Pa, {"v": E})["v"]["beta100"];             chk("planted: wrong age filter is caught", abs(b - ref_b) > 1e-4, b, ref_b)
print("\n".join(checks))
sys.exit(0 if all(c.startswith("passed") for c in checks) else 1)
