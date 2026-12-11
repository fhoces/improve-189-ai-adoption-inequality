"""Wealth and Assets Survey (WAS) to the model's inputs by total-income percentile (Sections 2.2 and 3.1).

Input 1, person file (CSV), one row per person and wave, columns (rename the WAS variables to these):
  person_id, household_id, wave (2016, 2018 or 2020 round), age, employee (1 = employee),
  self_employed (1 = self-employed or entrepreneur), occ (UK occupation code, same coding as the
  exposure file), hourly_wage (gross, pounds), weekly_hours, total_income (individual total income incl.
  benefits, plus household income split equally among adults, Figure 3 notes), weight (survey weight),
  deflator (price index of the interview date, 2019 = 1).
Input 2, occupation exposure file (CSV): occ, aioe, rti (built by occ_exposure.py).
Output: CSV with 100 rows: pct, omega_R, omega_AI, wage (mean hourly wage, 2019 pounds), n, hours.

Rules (PAPER lines 303 to 310, 321 to 332): waves 2016, 2018, 2020; working-age employees, self-employed
out; exposed = occupations with the highest index that make up a share s of total hours (s = 0.30 in the
working paper, one third in the October 2026 version); share exposed by total-income percentile.
"""
import io, argparse, numpy as np, pandas as pd


def read_csv(path):
    """Reads a CSV; a first line that starts with "MADE UP" (test files) is skipped."""
    with open(path) as fh:
        first = fh.readline()
    return pd.read_csv(path, skiprows=1 if first.startswith("MADE UP") else 0)


def exposed_flags(df, col, share, hours_col="hours_w"):
    occ = df.groupby("occ").agg(idx=(col, "first"), h=(hours_col, "sum")).sort_values("idx", ascending=False)
    cum = occ.h.cumsum() / occ.h.sum()
    # occupations whose cumulative hours, from the top, start below the threshold are exposed
    start = cum - occ.h / occ.h.sum()
    exposed = set(occ.index[start < share - 1e-12])
    return df.occ.isin(exposed).astype(float)


def prepare(person, exposure, share=0.30, age_min=16, age_max=64, waves=(2016, 2018, 2020),
            weighted=True, Z=100):
    d = person[person.wave.isin(waves)].copy()
    d = d[(d.age >= age_min) & (d.age <= age_max) & (d.employee == 1) & (d.self_employed != 1)]
    d = d.merge(exposure, on="occ", how="inner")
    d = d[(d.hourly_wage > 0) & (d.weekly_hours > 0)]
    d["w"] = d.weight if weighted else 1.0
    d["wage_real"] = d.hourly_wage / d.deflator
    d["inc_real"] = d.total_income / d.deflator
    d["hours_w"] = d.weekly_hours * d.w
    d["exp_R"] = exposed_flags(d, "rti", share)
    d["exp_AI"] = exposed_flags(d, "aioe", share)
    d = d.sort_values("inc_real", kind="mergesort")
    cw = d.w.cumsum() / d.w.sum()
    d["pct"] = np.minimum((np.ceil(cw * Z)).astype(int), Z)
    g = d.groupby("pct")
    out = pd.DataFrame({
        "omega_R": g.apply(lambda x: np.average(x.exp_R, weights=x.w)),
        "omega_AI": g.apply(lambda x: np.average(x.exp_AI, weights=x.w)),
        "wage": g.apply(lambda x: np.average(x.wage_real, weights=x.w)),
        "n": g.size(), "hours": g.hours_w.sum()}).reset_index()
    if len(out) != Z:
        raise ValueError(f"{len(out)} percentile groups, expected {Z}")
    return out, dict(workers=int(d.person_id.nunique()), households=int(d.household_id.nunique()), rows=len(d))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("person"); ap.add_argument("exposure"); ap.add_argument("out")
    ap.add_argument("--share", type=float, default=0.30, help="0.30 (working paper) or 0.3333 (Oct 2026)")
    ap.add_argument("--unweighted", action="store_true")
    a = ap.parse_args()
    out, counts = prepare(read_csv(a.person), read_csv(a.exposure), share=a.share, weighted=not a.unweighted)
    out.to_csv(a.out, index=False)
    print("counts", counts)
