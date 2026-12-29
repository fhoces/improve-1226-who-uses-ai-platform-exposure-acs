"""Equation (7), main specification (frozen point 5): weighted least squares of employment on z(E_o) x Post with fixed effects
for occupation, state and year and the person controls; standard errors clustered by state, factor G/(G-1).
The occupation effect is removed exactly by a weighted within-occupation transformation; state and year enter as dummies.
Because z(E_o) is constant within an occupation, the transformed regressor is z(E_o) times (Post minus its occupation mean)."""
import numpy as np

CONTROLS = ["female", "married", "hs", "sc", "ba", "age", "age2", "noc"]

def _design(P, rows, states, years):
    n = len(rows)
    cols = [P[c][rows].astype(np.float64) if c != "age2" else P["age"][rows].astype(np.float64) ** 2 for c in CONTROLS]
    X = np.empty((n, len(cols) + len(states) - 1 + len(years) - 1))
    for k, c in enumerate(cols):
        X[:, k] = c
    k = len(cols)
    st, yr = P["state"][rows], P["year"][rows]
    for s in states[1:]:
        X[:, k] = st == s; k += 1
    for y in years[1:]:
        X[:, k] = yr == y; k += 1
    return X

def estimate(P, variants, zmode="person", outcome="emp", chunk=400_000):
    """P: dict of arrays (panel). variants: name -> exposure by occupation index (NaN = missing).
    Returns name -> dict(beta100, se100, n, zmean, zsd)."""
    w = P["w"].astype(np.float64)
    occ = P["occ"]
    nocc = int(occ.max()) + 1
    post = (P["year"] >= 2023).astype(np.float64)
    y = P[outcome].astype(np.float64)
    states, years = np.unique(P["state"]), np.unique(P["year"])
    N = len(w)
    # occupation weighted means of y, post and every column of the design (computed once; the variant samples differ only by
    # whole occupations, so these means hold in every variant)
    W_o = np.bincount(occ, w, nocc)
    Wsafe = np.where(W_o > 0, W_o, 1)
    ybar = np.bincount(occ, w * y, nocc) / Wsafe
    pbar = np.bincount(occ, w * post, nocc) / Wsafe
    K = len(CONTROLS) + len(states) - 1 + len(years) - 1
    Xbar = np.zeros((nocc, K))
    for a in range(0, N, chunk):
        r = np.arange(a, min(N, a + chunk))
        X = _design(P, r, states, years)
        for k in range(K):
            Xbar[:, k] += np.bincount(occ[r], w[r] * X[:, k], nocc)
    Xbar /= Wsafe[:, None]
    res = {}
    for name, E_o in variants.items():
        E_o = np.asarray(E_o, dtype=np.float64)
        ok_o = ~np.isnan(E_o)
        rows_ok = ok_o[occ]
        if zmode == "person":
            zw = w * rows_ok
        else:  # employment-weighted moments
            zw = w * rows_ok * y
        Ep = np.where(rows_ok, E_o[np.where(ok_o[occ], occ, 0)], 0.0)
        mu = np.sum(zw * Ep) / np.sum(zw)
        sd = np.sqrt(np.sum(zw * (Ep - mu) ** 2) / np.sum(zw))
        z_o = np.where(ok_o, (np.nan_to_num(E_o) - mu) / sd if zmode != "none" else np.nan_to_num(E_o), 0.0)
        A = np.zeros((K + 1, K + 1)); b = np.zeros(K + 1)
        for a in range(0, N, chunk):
            r = np.arange(a, min(N, a + chunk)); r = r[rows_ok[r]]
            if len(r) == 0:
                continue
            o = occ[r]
            Z = np.empty((len(r), K + 1))
            Z[:, 0] = z_o[o] * (post[r] - pbar[o])
            Z[:, 1:] = _design(P, r, states, years) - Xbar[o]
            yt = y[r] - ybar[o]
            Zw = Z * w[r][:, None]
            A += Z.T @ Zw; b += Zw.T @ yt
        beta = np.linalg.solve(A, b)
        S = np.zeros((len(states), K + 1))
        sidx = {s: k for k, s in enumerate(states)}
        for a in range(0, N, chunk):
            r = np.arange(a, min(N, a + chunk)); r = r[rows_ok[r]]
            if len(r) == 0:
                continue
            o = occ[r]
            Z = np.empty((len(r), K + 1))
            Z[:, 0] = z_o[o] * (post[r] - pbar[o])
            Z[:, 1:] = _design(P, r, states, years) - Xbar[o]
            e = (y[r] - ybar[o]) - Z @ beta
            g = np.searchsorted(states, P["state"][r])
            for k in range(K + 1):
                S[:, k] += np.bincount(g, Z[:, k] * w[r] * e, len(states))
        Ainv = np.linalg.inv(A)
        G = len(states)
        V = Ainv @ (S.T @ S) @ Ainv * G / (G - 1)
        res[name] = dict(beta100=100 * beta[0], se100=100 * np.sqrt(V[0, 0]), n=int(rows_ok.sum()), zmean=mu, zsd=sd)
    return res
