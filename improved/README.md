# Row 189: "AI Adoption and Inequality" (Rockall, Tavares and Pizzinelli, IMF WP/25/68, 2025): improvement build

Built 2026-12-10 by Opus 5.5 for the census of analyses of AI and the US economy. The authors published no code
or data. This folder holds Python code for the chain of the paper's main output (Table 2, AI baseline: change in
the wage Gini and the wealth Gini between the 2014 and 2048 steady states of a UK model) and its checks. The
household model is a translation of the public code of Moll, Rachel and Restrepo (2022), on which the paper builds.

## What runs now and what does not

- Runs and is checked: the household model and the shift-share (against MRR's own results and files), the UK aggregate calibration (against
  the printed targets of the October 2026 version's Table 1), the Gini code (against a closed form). See
  out/checks.txt.
- Runs only on made-up files: the whole chain from survey rows to Table 2 (test/RESULT.txt, passed or failed only).
- Not run: the chain on the Wealth and Assets Survey, which needs a UK Data Service account.

## Scripts (code/)

- mrr_model.py: steady state of MRR's household block (equations_v10.m, calibration_routine_v10.m, the
  steady-state part of numerical_exercise_v10.m); returns, portfolio share kappa, Pareto exponents; sector block
  (capital, output and wages per hour by sector).
- shift_share.py: sector capital shares by percentile (MRR's Stata do-file, adapted), eta_z, psi_z, A.
- gini.py: weighted Gini; wage Gini over sectors; wealth Gini over MRR's stationary wealth distributions
  (effective wealth = financial + human wealth w_z/(r_B - g), MRR appendix B).
- was_prep.py: survey rows to 100 total-income percentiles (exposure shares, mean hourly wage).
- occ_exposure.py: US O*NET-based scores to UK occupation codes through ISCO-08.
- run_chain.py: automation (1980 to 2014) and AI baseline (2014 to 2048) scenarios; writes a JSON with the
  Table 2 rows (wage Gini, wealth Gini, capital share, output, mean wages), in p.p. or percent.
- check_mrr_us.py, check_uk_aggregates.py, check_shift_share_us.py: checks 1, 2 and 5 of out/checks.txt.

## Inputs and how to get them

- inputs/mrr/19417_Data_and_Programs.zip: MRR replication package, Econometrica supplementary material
  (address and sha256 in inputs/SOURCES.tsv). Extract numerical_analysis/ and model_calibration/ into
  inputs/mrr/extract/ (done).
- inputs/rockall-2026-10.pdf: the October 2026 version of the paper (Table 1 with the capital shares).
- Wealth and Assets Survey (not here): UK Data Service, End User Licence (as far as known, not checked),
  waves of 2016, 2018 and 2020 (rounds 5 to 7). Rename the variables to the layout in was_prep.py's docstring.
- AIOE scores (Felten, Raj and Seamans 2021): public, GitHub AIOE-Data; a copy is on the census disk
  (stage-a/run1b/277-method-link-advances-artificial/materials/AIOE-Data-AIOE-main.zip).
- Routine task index: built from O*NET task measures as in Acemoglu and Autor (2011) (not built here).
- Crosswalks: US SOC to ISCO-08 (US Bureau of Labor Statistics) and ISCO-08 to the UK occupation code of the
  survey (ONS). Not fetched.

## How to run

    python3 code/check_mrr_us.py inputs/mrr/extract/replication_july_2022_ecma
    python3 code/check_uk_aggregates.py [--lam 0.5]
    python3 code/occ_exposure.py scores.csv us_to_isco.csv isco_to_uk.csv exposure.csv
    python3 code/was_prep.py person.csv exposure.csv percentiles.csv [--share 0.30|0.3333] [--unweighted]
    python3 code/run_chain.py percentiles.csv table2.json [--version oct|wp] [--lam 0.5] [--ai_rule eta|wage] [--wealth financial|effective] [--Y 1]
    cd test && python3 make_test_files.py . && python3 run_test.py

Python 3 with numpy, pandas, scipy. Every choice the paper does not settle is in out/choices.tsv.

## Match rule for the main output (to confirm by the project lead)

Both Gini changes within 4 percent of the printed changes (-1.73 and +7.18 p.p.), same sign; no Gini level is
printed, so the rule cannot be set in levels. Stricter reading: rounding to the printed two decimals.
