# Who Uses AI? Platform selection and occupational AI exposure: a re-run from public data

This folder rebuilds the main number of "Who Uses AI? Platform Selection and the Measurement of Occupational AI Exposure"
(Yin and Ogut, 2026, arXiv 2605.21743, version 2) from public raw data: the ratio of the largest to the smallest employment
coefficient across the platform-derived exposure measures (printed: 1.9, abstract and Table 3 Panel A).
The authors offer their code and data on request only. All code here is ours, written from the paper.

## Data (none of it is stored here)
- American Community Survey one-year person records, 2015-2019 and 2021-2024, from the Census Bureau API (the API has no
  2020 one-year file). One request per state and year, filtered on the server to ages 16 to 64 and class of worker 1 to 5.
  A free API key is needed; the code reads it at run time from `~/.config/census/key` and never writes it.
- Anthropic Economic Index (Hugging Face dataset Anthropic/EconomicIndex): Wave 1, Wave 3 and Wave 5 task shares, the
  March 2026 composite of Massenkoff and McCrory, and the task-match file of December 2026.
- Microsoft "Working with AI" applicability scores (github.com/microsoft/working-with-ai).
Addresses, sizes and checksums: `inputs/SOURCES.tsv`.

## Run
    python3 code/pull_acs.py <data>/acs          # about 1 GB, one request per state and year
    python3 code/run_all.py <data> out           # <data> holds acs/ and exposure/
Tests on made-up files: `python3 -I test/test_regress.py` and `python3 -I test/test_panel.py <data>/exposure <scratch>`.

## What is not rebuilt
The two workforce-reweighted variants (they need the BLS OEWS May 2024 file, which refuses scripts) and the composite with
Wave 5 weights (the public task file does not hold the terms of the composite). The year 2020 is missing.
