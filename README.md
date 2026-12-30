# Improvement of "Who Uses AI? Platform Selection and the Measurement of Occupational AI Exposure" (Yin and Ogut)

arXiv 2605.21743, version 2, May 2026.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written
from the paper by the census project, that rebuilds the paper's main number (the ratio of the largest to the smallest employment
coefficient across platform-based exposure measures, printed as 1.9) from public raw files, with tests and checks against the
printed numbers. Our result is 2.41, a miss. Everything is in `improved/`. It holds none of the authors' materials and no input
data. Most exposure measures come from Anthropic, the maker of the model that wrote this code.

## Where to get the original materials

- **The paper**: https://arxiv.org/abs/2605.21743. The authors offer code and data on request; no public package was found.
- **American Community Survey one-year person records** (public, Census Bureau API, a free key from the Census Bureau): one request
  per state and year, 2015 to 2019 and 2021 to 2024, `https://api.census.gov/data/{year}/acs/acs1/pums?get=...&for=state:{st}&AGEP=16:64&COW=1:5&key=KEY`
  (the variables are in `improved/code/pull_acs.py`). The API has no one-year file for 2020; the paper uses the survey through IPUMS.
- **Anthropic Economic Index** (public, Hugging Face dataset Anthropic/EconomicIndex): the task shares of Waves 1, 3 and 5, the
  March 2026 composite exposure and the task-match file.
- **Microsoft "Working with AI" applicability scores** (public): https://github.com/microsoft/working-with-ai.

Every input file with its address, size and sha256 is in `improved/inputs/SOURCES.tsv`.

## Running

See `improved/README.md`. The pull is about 1 GB uncompressed; the full run takes about 17 to 19 minutes and 2.4 GB of memory on two cores.

**30 December 2026.** A sensitivity that reads grouped ACS occupation codes as groups (switch `GROUPED_CODES` in `improved/code/crosswalk.py`, off by default) gives a ratio of 2.04, within 10 percent of 1.9, but through other measures than the paper's and with none of the seven coefficients within 10 percent of its printed value. The level stays 4. See the note of 30 December 2026 in the report and `improved/out/after-miss-grouped/`.
