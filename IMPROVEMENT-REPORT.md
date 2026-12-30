# Improvement report: Who Uses AI? Platform selection and occupational AI exposure

| | |
|---|---|
| Study | Who Uses AI? Platform Selection and the Measurement of Occupational AI Exposure |
| Authors | Michelle Yin and Burhan Ogut, 2026 |
| Version used | arXiv 2605.21743, version 2 (27 May 2026); version 1 for its Online Appendix D |
| Census score before | 2 of 6: method described in detail; no code or data published |
| Census score after | 4 of 6: our code runs from public raw data; the main number misses |
| Date | 29 December 2026 |
| Done by | Claude Opus, under the census project's improvement protocol |
| Cost | 8.72 dollars at API list prices: 5.46 for the searches, the code and its checks and 3.26 for the second check and this repository |

## 1. Summary
The authors offer their code and data on request only. This improvement rebuilds the paper's difference-in-differences regression from public raw data: American Community Survey person records from the Census Bureau API and the public platform exposure files. The main number, the ratio of the largest to the smallest employment coefficient across platform measures, comes out at 2.41 against the printed 1.9, a miss.

## 2. What the authors published
The paper and its two arXiv versions. Page 1 says that data and replication materials are available on request from the corresponding author. Version 1, Appendix D.9, describes a replication package with no address. Searches of GitHub, Zenodo, Hugging Face, the authors' pages and two web searches (25 December 2026) found no package. OSF and Harvard Dataverse refused the script.

## 3. What was improved
Code of ours that pulls the person records for 2015 to 2019 and 2021 to 2024 (ages 16 to 64, wage and salary class of worker), builds seven of the ten exposure measures from public files, links them to ACS occupation codes, and runs equation (7) of the paper: employment on the z-scored exposure times a post-2022 indicator, with occupation, state and year fixed effects, the stated controls, person weights and state clusters (`code/`). The estimator equals a direct dummy-variable regression on made-up data to six decimals (`test/`).

## 4. How it was checked
- Main number (Table 3 Panel A; abstract): ours 2.405, printed 1.9. Outside the 4 percent band and does not round to 1.9: a miss.
- The largest and smallest coefficients come from other measures than in the paper: ours Claude.ai Wave 1 (-0.215) and the composite (-0.090); the paper's Claude.ai Wave 5 (-0.222) and Claude.ai Wave 1 (-0.116).
- Each coefficient (beta x 100, ours against printed): composite -0.090 / -0.139; Claude.ai W1 -0.215 / -0.116; W3 -0.185 / -0.163; W5 -0.190 / -0.222; first-party API W3 -0.206 / -0.144; API W5 -0.211 / -0.152; Copilot -0.140 / -0.191. Standard errors are 0.029 to 0.038, against 0.033 to 0.042 printed. All seven have the paper's sign; none lies within 4 percent.
- Weighted employment share: 0.850 in the regression sample of the conversation-share measures (0.848 over all 13.0 million linked person-years) against 0.844 printed in Table 1 for the analytic sample.
- Runner-ups frozen in advance (diagnostics, all misses): 2018 to 2024 only 2.54; averages for all measures 2.38; full task share to each occupation 2.43; employment-weighted z-scores 2.51; unemployed left out, as Appendix D.1 of version 1 reads, 8.80 with coefficients near zero or positive. The last one supports keeping the unemployed, as frozen.
- Tests on made-up files: the estimator against statsmodels (coefficient and clustered standard error); filters and code map of the panel. Errors planted in the estimator's inputs (no weights, exposure on the wrong occupation, z-score skipped, a smaller age range) all change the coefficient and are caught. The tests do not cover the steps before the estimator: in the second check, errors planted in the code (weights not read, exposure attached to the next occupation code, a wrong SOC key in the exposure files, ages 16 to 70 in the request) passed every test; only a wrong employment-status filter was caught.
- A first run from a clean copy gave other numbers: two wildcard occupation codes with the same digits (for example 1721XX and 1721YY) were ordered at random. Ties now go to the lowest code; that first run (ratio 2.55) is void, and every number above comes from the fixed code, run twice.
- Second check by a new agent (29 December 2026). Its own program, written from the frozen choices before it opened this code, gave 2.345 with the same samples (same N in all seven variants) and the same exposure values for every occupation code. The whole gap to 2.405 comes from two 2010-basis codes (15113X and 47XXXX): this code leaves out, when it links a 2010 wildcard code, the SOC codes that have an ACS code of their own, as the frozen rule does for 2018-basis codes; the frozen rule for 2010-basis codes does not say so. With that reading the checker's program gives 2.405 and all seven coefficients to four decimals. A run from a clean copy (no saved intermediate files) gave identical coefficients. One state-year (Wyoming 2024) pulled again from the API gave the same 2,846 records, in another order. Both readings are misses.
- Under the frozen rule, an ACS code without an X that groups several SOC codes (for example 412010 cashiers, 533030 truck drivers, 251000 postsecondary teachers) covers no SOC code, and the codes 1721YY, 1940YY, 434YYY and 4750YY lose their SOC codes to the XX code with the same digits. These 110 of 529 occupation codes leave every regression: about 3.07 million of the 12.98 million linked person-years. A sensitivity run by the second checker that reads such codes as groups keeps 13.2 million person-years and gives 2.03, also a miss.
- The tie rule (lowest code) was added after the first run. Giving the ties to the YY codes instead gives 2.53; the void first run gave 2.55. The rule moved the main number by about 0.13 toward 1.9, and it gives the same result as the frozen text read literally (only X marks a wildcard). It does not change the miss.

## 5. What it does not do
It does not use the year 2020: the API has no one-year 2020 file. It does not build the two workforce-reweighted measures (they need the BLS OEWS May 2024 file, which refuses scripts) or the composite with Wave 5 weights (the public task file holds one value per task, not the terms of the composite). It does not use the authors' occupation crosswalk, which is not public. It does not rebuild the wage and labor-force columns or Panel B.

## 6. Choices the paper does not state
Listed with their place in the paper in `out/choices.tsv` and frozen before any run in `log/frozen.txt`. The ones that matter most: how 2015 to 2017 occupation codes (SOC 2010 basis) are linked to 2018 codes; how detailed SOC codes are assigned to ACS codes with wildcards (sum for conversation shares, mean for scores); how task shares are split across occupations that share a task; whether the unemployed stay in the sample.

## 7. How to get the data
- American Community Survey one-year person records: Census Bureau API (free key), one request per state and year; about 784 MB uncompressed for the nine years.
- Anthropic Economic Index, Hugging Face dataset Anthropic/EconomicIndex (Wave 1, Wave 3, Wave 5 files; the March 2026 composite; the December 2026 task-match file). The index and the composite are published by Anthropic, the maker of the model that carried out this improvement.
- Microsoft "Working with AI" applicability scores, GitHub microsoft/working-with-ai.
The repository holds no data. Addresses, sizes and checksums are in `inputs/SOURCES.tsv`.

## 8. How to run it
Python 3.11 with numpy, pandas and (for the tests) statsmodels. `python3 code/pull_acs.py <data>/acs`, then `python3 code/run_all.py <data> out`. The full run with runner-ups takes about 17 to 19 minutes on two cores and about 2.4 GB of memory.

## 9. Files
`code/` (pull, exposure measures, crosswalk, panel, estimator, run), `test/` (made-up data tests, printed targets, comparison), `inputs/SOURCES.tsv`, `out/` (coefficients, checks, choices), `log/frozen.txt` (choices frozen before the run).

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 4 of 6, does not change. The main number, 2.405 against 1.9 (27 percent above), is still a miss, and no single coefficient lies within 10 percent of its printed value (the closest, 13.5 percent off). The second checker's sensitivity run that reads grouped codes as groups gives 2.03, 6.8 percent above 1.9 and so within 10 percent. That reading was not fixed before the run; whether it counts as a form found after a miss is left to the project lead.

## Note of 30 December 2026: the grouped-codes reading checked, the level stays 4

The note above left open whether the second checker's grouped-codes reading (2.03) counts as a form found after a miss. On 30 December 2026 the project lead asked for that reading to be run in this code and its seven coefficients compared with the printed ones first. The rule for the decision was written down before the run (`log/after-miss-rule-2026-12-30.txt`): the ratio within 10 percent of 1.9, the same two measures as largest and smallest as in the paper, and at least four of the seven coefficients within 10 percent.

The reading is a switch in `code/crosswalk.py`, off by default: with `GROUPED_CODES` set to the exposure folder, an ACS occupation code of digits only that is not itself a SOC detailed code acts as a wildcard on its digits with trailing zeros stripped (412010 covers 41201x). It is a sensitivity, not the rule fixed before the run. With the switch off every default cover map is identical to before, and the tests pass. Results are in `out/after-miss-grouped/`.

- Ratio: 2.037 against 1.9, 7.2 percent above: within 10 percent.
- Largest and smallest: 1P API Wave 5 (-0.177) and Claude.ai Wave 3 (-0.087); in the paper, Claude.ai Wave 5 (-0.222) and Claude.ai Wave 1 (-0.116).
- Coefficients (beta x 100, ours against printed): composite -0.092 / -0.139; Claude.ai W1 -0.155 / -0.116; W3 -0.087 / -0.163; W5 -0.123 / -0.222; 1P API W3 -0.173 / -0.144; API W5 -0.177 / -0.152; Copilot -0.166 / -0.191. All seven have the paper's sign; none is within 10 percent (the closest, Copilot, is 13 percent off).
- The second checker's own program, set the same way on three occupation codes, gives 2.037 and the same seven coefficients to four decimals.

The ratio lands near 1.9 through other measures than the paper's, and the coefficients themselves do not agree with the printed ones. A form that gives the main number but misses the study's own other figures does not count as a form found after a miss (the project lead's ruling on another study, 29 December 2026). The level stays 4 of 6, a miss.
