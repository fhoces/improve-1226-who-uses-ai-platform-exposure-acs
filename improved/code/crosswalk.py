"""Occupation crosswalk (frozen point 2). ACS SOCP codes: digits, with letters (X, Y) as wildcards at the end."""
import csv, os, collections, re

# Grouped codes: sensitivity, not the frozen rule; added 30 December 2026. Off unless GROUPED_CODES=<exposure folder> is set.
# Then an ACS code of digits only that is not itself a SOC detailed code (universe: SOC codes of task_matches, both bases,
# the composite and the Copilot file) acts as a wildcard on its digits with trailing zeros stripped (412010 -> 41201).
GROUPED = os.environ.get("GROUPED_CODES")
_SOCDET = None

def _grouped(code):
    global _SOCDET
    if not GROUPED or not code.isdigit():
        return False
    if _SOCDET is None:
        _SOCDET = set()
        with open(os.path.join(GROUPED, "labor_market_impacts_2026_12_task_matches.csv"), newline="") as f:
            for r in csv.DictReader(f):
                _SOCDET |= {c.strip()[:7].replace("-", "") for c in r["onetsoc_code_27_2"].split(";") if c.strip()}
                _SOCDET.add(r["onetsoc_code_20_1"][:7].replace("-", ""))
        for fn, col in (("labor_market_impacts_2026_03_job_exposure.csv", "occ_code"), ("copilot_ai_applicability_scores.csv", "SOC Code")):
            with open(os.path.join(GROUPED, fn), newline="") as f:
                _SOCDET |= {r[col].strip()[:7].replace("-", "") for r in csv.DictReader(f)}
    return code not in _SOCDET

def is_wild(code):
    return bool(re.search(r"[^0-9]", code)) or _grouped(code)

def prefix(code):
    if _grouped(code):
        return code.rstrip("0")
    m = re.match(r"^[0-9]*", code)
    return m.group(0)

def cover_map(acs_codes, soc_universe):
    """SOC detailed code -> ACS code covering it (rule b): an exact ACS code without wildcard, else the wildcard code with the
    longest digit prefix that the SOC code starts with. SOC codes with no cover are left out."""
    exact = {c for c in acs_codes if not is_wild(c)}
    # ties (same digit prefix, e.g. 1721XX and 1721YY): the lowest code, so that the result never depends on set order
    wild = sorted([c for c in acs_codes if is_wild(c)], key=lambda c: (-len(prefix(c)), c))
    out = {}
    for s in soc_universe:
        if s in exact:
            out[s] = s
            continue
        for w in wild:
            p = prefix(w)
            if p and s.startswith(p):
                out[s] = w
                break
    return out

def acs_value(soc_values, cmap, how):
    """Measure by ACS code: sum (shares) or unweighted mean (intensities) over the SOC codes it covers."""
    groups = collections.defaultdict(list)
    for s, v in soc_values.items():
        if s in cmap and v == v:
            groups[cmap[s]].append(v)
    if how == "sum":
        return {a: sum(v) for a, v in groups.items()}
    return {a: sum(v) / len(v) for a, v in groups.items()}

def code10_to_18(acs10, acs18, matches_file, soc18_universe):
    """2010-basis ACS code -> 2018-basis ACS code (rule a): same code if it occurs in 2018-2024; else the 2018-basis code linked
    by the most task rows of task_matches.csv (ties: lowest code); else None."""
    soc10_links = collections.defaultdict(list)   # SOC 2010 six-digit -> list of SOC 2018 six-digit (one per task-row link)
    with open(matches_file, newline="") as f:
        for r in csv.DictReader(f):
            s10 = r["onetsoc_code_20_1"][:7].replace("-", "")
            for c in r["onetsoc_code_27_2"].split(";"):
                if c.strip():
                    soc10_links[s10].append(c.strip()[:7].replace("-", ""))
    c10 = cover_map(acs10, set(soc10_links))
    c18 = cover_map(acs18, soc18_universe | {s for l in soc10_links.values() for s in l})
    out = {}
    for a in acs10:
        if a in acs18:
            out[a] = a
            continue
        cnt = collections.Counter()
        for s10, a10 in c10.items():
            if a10 == a:
                for s18 in soc10_links[s10]:
                    if s18 in c18:
                        cnt[c18[s18]] += 1
        if cnt:
            top = max(cnt.values())
            out[a] = min(k for k, v in cnt.items() if v == top)
        else:
            out[a] = None
    return out
