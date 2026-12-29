"""Pull the ACS one-year PUMS person records the regression needs from the Census Bureau API, one request per state and
year, server-filtered (ages 16-64, class of worker 1-5). Usage: python3 code/pull_acs.py <output folder>
The API key is read at run time (census_api.py); it is never written: kept addresses carry key=KEY."""
import sys, os, gzip, json, hashlib, time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from census_api import get, kept_url, mask

YEARS = [2015, 2016, 2017, 2018, 2019, 2021, 2022, 2023, 2024]   # 2020: no one-year file in the API
STATES = ["01","02","04","05","06","08","09","10","11","12","13","15","16","17","18","19","20","21","22","23","24","25","26",
          "27","28","29","30","31","32","33","34","35","36","37","38","39","40","41","42","44","45","46","47","48","49","50",
          "51","53","54","55","56"]
VARS = "SOCP,ESR,AGEP,SEX,MAR,SCHL,NOC,PWGTP"

def one(task):
    out, y, st = task
    fn = os.path.join(out, f"acs1_{y}_{st}.json.gz")
    base = f"https://api.census.gov/data/{y}/acs/acs1/pums"
    params = [("get", VARS), ("for", f"state:{st}"), ("AGEP", "16:64"), ("COW", "1:5")]
    if os.path.exists(fn):
        return fn, "kept", None
    for attempt in range(4):
        code, body = get(base, params, max_time=600)
        if code == "200" and body.startswith(b"["):
            json.loads(body)  # must parse
            with gzip.open(fn + ".part", "wb") as f:
                f.write(body)
            os.replace(fn + ".part", fn)
            return fn, "200", len(body)
        time.sleep(5 * (attempt + 1))
    return fn, mask(f"failed {code} {body[:200]!r}"), None

def main(out):
    os.makedirs(out, exist_ok=True)
    tasks = [(out, y, s) for y in YEARS for s in STATES]
    tot = 0
    with ThreadPoolExecutor(2) as ex, open(os.path.join(out, "pull-log.tsv"), "a") as log:
        for fn, status, n in ex.map(one, tasks):
            tot += n or 0
            log.write(f"{os.path.basename(fn)}\t{status}\t{n}\n"); log.flush()
            if status not in ("200", "kept"):
                print("FAILED", os.path.basename(fn), status)
    print("bytes pulled this run (uncompressed):", tot)
    with open(os.path.join(out, "requests.txt"), "w") as f:
        for y in YEARS:
            f.write(kept_url(f"https://api.census.gov/data/{y}/acs/acs1/pums",
                             [("get", VARS), ("for", "state:<FIPS>"), ("AGEP", "16:64"), ("COW", "1:5")]) + "\n")

if __name__ == "__main__":
    main(sys.argv[1])
