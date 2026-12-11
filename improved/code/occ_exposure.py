"""Occupation exposure for UK occupations from US O*NET-based scores (Section 2.1).

The crosswalk is not stated in the working paper; the October 2026 version works at ISCO-08 4-digit
(its line 2652). Inputs (CSV): scores (us_soc, aioe, rti), us_to_isco (us_soc, isco08), isco_to_uk
(isco08, occ). A score is averaged over the US codes mapped to each ISCO code, then over the ISCO codes
mapped to each UK code (unweighted means: a choice, see out/choices.tsv).
"""
import sys, pandas as pd

def build(scores, us_to_isco, isco_to_uk):
    s = scores.merge(us_to_isco, on="us_soc").groupby("isco08")[["aioe", "rti"]].mean().reset_index()
    return s.merge(isco_to_uk, on="isco08").groupby("occ")[["aioe", "rti"]].mean().reset_index()

if __name__ == "__main__":
    sc, a, b, out = sys.argv[1:5]
    build(pd.read_csv(sc), pd.read_csv(a), pd.read_csv(b)).to_csv(out, index=False)
