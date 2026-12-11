# Improvement of "AI Adoption and Inequality" (Rockall, Tavares and Pizzinelli)

IMF Working Paper 25/68.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds the code of one improvement made by the census of quantitative analyses of AI and the US economy.
It was carried out on 10 December 2026. It holds code and our check results, and no data.

## What is original and what is improved

| Folder | What it holds | Who wrote it |
|---|---|---|
| `original/` | A README: the authors published no code and no data | (nothing of the authors' to copy) |
| `improved/` | Python code for the paper's chain: occupation exposure to AI, the survey preparation, a translation of the household model of Moll, Rachel and Restrepo (2022), the shift-share of AI exposure, and the Gini coefficients of Table 2; checks against Moll, Rachel and Restrepo's own US results and against the UK targets the paper prints; a test on made-up files | the census project (the household model translated from the public code of Moll, Rachel and Restrepo) |

## How to get the data

The Wealth and Assets Survey from the UK Data Service, under its End User Licence; the occupation exposure scores and
crosswalks as described in `improved/README.md`; Moll, Rachel and Restrepo's replication package from the Econometric
Society (for the checks). See `improved/inputs/SOURCES.txt`. Nothing licensed was obtained in this improvement.

## Running

Python 3 with numpy, scipy and pandas. The commands are in `improved/README.md`. The census project ran the two model
checks and the test again from this repository's copy, with the same results; the test passed all 19 checks.
