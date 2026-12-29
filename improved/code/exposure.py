"""Exposure measures by six-digit SOC 2018 code (frozen point 3). Usage: python3 code/exposure.py <exposure folder> <out tsv>
Measures: A baseline composite, C/D/E Claude.ai W1/W3/W5, F/G 1P API W3/W5, H Copilot raw. J (composite with Wave 5 weights)
is not built: task_penetration.csv holds one penetration value per task and not the terms of the composite."""
import sys, os, csv, collections
import pandas as pd

AEI = {  # variant: (file, platform filter or None)
    "C_claude_W1": "release_2025_02_10_onet_task_mappings.csv",
    "D_claude_W3": "release_2025_09_15_data_intermediate_aei_raw_claude_ai_2025-08-04_to_2025-08-11.csv",
    "E_claude_W5": "release_2026_03_24_data_aei_raw_claude_ai_2026-02-05_to_2026-02-12.csv",
    "F_api_W3": "release_2025_09_15_data_intermediate_aei_raw_1p_api_2025-08-04_to_2025-08-11.csv",
    "G_api_W5": "release_2026_03_24_data_aei_raw_1p_api_2026-02-05_to_2026-02-12.csv",
}
MATCHES = "labor_market_impacts_2026_12_task_matches.csv"
COMPOSITE = "labor_market_impacts_2026_03_job_exposure.csv"
COPILOT = "copilot_ai_applicability_scores.csv"

def norm(t):
    return " ".join(str(t).strip().lower().split())

def soc6(code):
    return str(code).strip()[:7].replace("-", "")

def task_links(folder, full_share=False):
    """task text (normalized) -> list of O*NET-SOC 2019 codes it links to (union over rows)."""
    links = collections.defaultdict(set)
    with open(os.path.join(folder, MATCHES), newline="") as f:
        for r in csv.DictReader(f):
            if r["onetsoc_code_27_2"].strip():
                for c in r["onetsoc_code_27_2"].split(";"):
                    if c.strip():
                        links[norm(r["task_20_1"])].add(c.strip())
    universe = {soc6(c) for s in links.values() for c in s}
    return links, universe

def aei_shares(folder, fname):
    path = os.path.join(folder, fname)
    if fname.endswith("onet_task_mappings.csv"):
        d = pd.read_csv(path)
        return dict(zip(d.task_name.map(norm), d.pct))
    out = {}
    for ch in pd.read_csv(path, chunksize=500_000, dtype=str):
        ch = ch[(ch.geo_id == "GLOBAL") & (ch.facet == "onet_task") & (ch.variable == "onet_task_pct")]
        for t, v in zip(ch.cluster_name, ch.value):
            if norm(t) in ("none", "not_classified"):
                continue
            out[norm(t)] = float(v)
    return out

def build(folder, full_share=False):
    links, universe = task_links(folder)
    cols, report = {}, []
    for var, fname in AEI.items():
        sh = aei_shares(folder, fname)
        occ = collections.defaultdict(float)
        matched = 0.0
        for t, p in sh.items():
            occs = links.get(t)
            if not occs:
                continue
            matched += p
            for c in occs:
                occ[soc6(c)] += p if full_share else p / len(occs)
        cols[var] = {s: occ.get(s, 0.0) for s in universe}
        report.append(f"{var}\ttasks {len(sh)}\tshare total {sum(sh.values()):.3f}\tshare linked {matched:.3f}")
    comp = pd.read_csv(os.path.join(folder, COMPOSITE))
    cols["A_composite"] = comp.groupby(comp.occ_code.map(soc6)).observed_exposure.mean().to_dict()
    cop = pd.read_csv(os.path.join(folder, COPILOT))
    cols["H_copilot"] = cop.groupby(cop["SOC Code"].map(soc6)).ai_applicability_score.mean().to_dict()
    df = pd.DataFrame(cols)
    df.index.name = "soc6"
    return df.sort_index(), report

if __name__ == "__main__":
    full = len(sys.argv) > 3 and sys.argv[3] == "full_share"
    df, rep = build(sys.argv[1], full_share=full)
    df.to_csv(sys.argv[2], sep="\t", float_format="%.8g")
    print("\n".join(rep)); print(df.notna().sum().to_string())
