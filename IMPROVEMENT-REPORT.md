# Improvement report: AI Adoption and Inequality

| | |
|---|---|
| Study | AI Adoption and Inequality |
| Authors | Emma Rockall, Marina M. Tavares and Carlo Pizzinelli, 2025 |
| Version used | IMF Working Paper 25/68; parameter values from the October 2026 version where the working paper leaves them unprinted |
| Census score before | 3 of 7: method described in detail, no code or data published |
| Census score after | 4 of 7: code written by the census project, not run on the survey; marks "our code" and "our translation of the public code of Moll, Rachel and Restrepo (other authors)" |
| Date | 10 December 2026 |
| Done by | Claude Opus 5.5 (search, plan, code and checks), under the census project's improvement protocol |
| Cost | 7.30 dollars at list prices (search, plan, code and checks) |

## 1. Summary
The paper's main output, Table 2, says that AI adoption in the UK lowers the wage Gini by 1.73 points and raises the
wealth Gini by 7.18 points between steady states. It builds on the household model of Moll, Rachel and Restrepo (2022)
and on the Wealth and Assets Survey, which is licensed. The authors published no code. This repository adds Python code
for the whole chain, with the household model translated from Moll, Rachel and Restrepo's public code and checked
against their own results. The study moves from 3 to 4 of 7: code now exists, though the main output needs the survey.

## 2. What the authors published
The paper only. See `original/README.md`. A later version of October 2026 prints parameter values the working paper
leaves out (capital shares and return targets), which the code uses by default.

## 3. What was improved
Code for each step: exposure of occupations to AI mapped to UK occupations, the survey preparation by wage percentile,
the household model, the shift-share that turns exposure into a change in the capital share, and the Gini coefficients.
`improved/out/choices.tsv` lists 16 choices with the paper's lines.

## 4. How it was checked
- The household model, run on Moll, Rachel and Restrepo's US calibration, gives their numbers: 0.5425 and 0.6543 for
  the inverse Pareto tail, 1.3213 and 1.4973 for the wealth-income ratio, as their own code gives.
- The UK calibration with the October 2026 parameters gives the paper's printed targets: a discount rate of 1.75
  percent against 1.8 (1980) and 2.98 against 3.0 (2014); a ratio of 1.359 against 1.35 and a tail of 0.458 against
  0.46 in 1980.
- The Gini of a Pareto distribution, computed on a grid, equals the closed form (0.29870 against 0.29870).
- The shift-share, on Moll, Rachel and Restrepo's own files, gives their values (mean exposure 0.449573, both).
- A test on made-up files passed all 19 checks. The census project ran the checks and the test again from this
  repository's copy with the same results. No number from the made-up files is kept.
- The main output itself, the two Gini changes, is not checked: it needs the Wealth and Assets Survey.

## 5. What it does not do
It does not reproduce Table 2. It does not fetch the occupation exposure scores or the crosswalks; the README says
where each comes from. It does not build the routine task index of the paper's robustness checks.

## 6. Choices the paper does not state
The main ones: the October 2026 parameter values by default (the working paper prints no capital share levels); a
parameter of the household model, lambda, at Moll, Rachel and Restrepo's 1/2; uniform 1980 sector shares; the AI
shift-share holding exposure at 2014, so the capital share rises 5.5 points as the paper says; the wealth Gini on
financial wealth; a 30 percent hours threshold (one third in the October version, a switch); ages 16 to 64; survey
weights on. All in `improved/out/choices.tsv`.

## 7. How to get the data
The Wealth and Assets Survey: UK Data Service, End User Licence. Moll, Rachel and Restrepo's package: the Econometric
Society's page of their article. The repository holds no data.

## 8. How to run it
Python 3; the commands are in `improved/README.md`.

## 9. Files
`original/README.md`: what the authors published. `improved/code/`: the scripts. `improved/out/`: the checks and the
choices. `improved/test/`: the test on made-up files (the made-up files are written by `make_test_files.py`).
