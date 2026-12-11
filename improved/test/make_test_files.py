"""Writes tiny made-up WAS-shaped files. MADE UP, FOR EXECUTION ONLY: no number from them is reported.
Planted pattern: AI exposure rises with income, routine exposure falls with income."""
import numpy as np, pandas as pd, sys
rng = np.random.default_rng(7); out = sys.argv[1]
nocc = 60; occ = np.arange(1000, 1000 + nocc)
level = rng.normal(0, 1, nocc)                       # occupation pay level
aioe = level + rng.normal(0, 0.3, nocc)              # planted: exposure follows pay
rti = -level + rng.normal(0, 0.3, nocc)
hdr = "MADE UP, FOR EXECUTION ONLY\n"
with open(out + "/exposure.csv", "w") as f:
    f.write(hdr); pd.DataFrame({"occ": occ, "aioe": aioe, "rti": rti}).to_csv(f, index=False)
n = 6000; o = rng.integers(0, nocc, n)
wage = np.exp(2.6 + 0.4 * level[o] + rng.normal(0, 0.3, n))
hours = rng.integers(10, 50, n)
p = pd.DataFrame({"person_id": np.arange(n), "household_id": np.arange(n) // 2,
                  "wave": rng.choice([2014, 2016, 2018, 2020], n), "age": rng.integers(14, 75, n),
                  "employee": (rng.random(n) < 0.9).astype(int), "self_employed": (rng.random(n) < 0.1).astype(int),
                  "occ": occ[o], "hourly_wage": wage, "weekly_hours": hours,
                  "total_income": wage * hours * 52 * np.exp(rng.normal(0.1, 0.2, n)),
                  "weight": rng.uniform(0.5, 2, n), "deflator": 1.0})
with open(out + "/person.csv", "w") as f:
    f.write(hdr); p.to_csv(f, index=False)
