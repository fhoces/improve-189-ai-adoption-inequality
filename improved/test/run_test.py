"""End-to-end run on the made-up files. Writes only passed or failed to RESULT.txt."""
import sys, os, json, numpy as np, pandas as pd
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(T, "..", "code"))
import was_prep, run_chain, shift_share as ss
res = {}
def check(name, cond):
    res[name] = "passed" if bool(cond) else "failed"
try:
    per, counts = was_prep.prepare(was_prep.read_csv(T + "/person.csv"), was_prep.read_csv(T + "/exposure.csv"))
    per.to_csv(T + "/percentiles.csv", index=False)
    check("was_prep gives 100 percentile rows", len(per) == 100)
    check("sample rules drop out-of-range ages and the 2014 wave", counts["rows"] < 6000)
    lo, hi = per.omega_AI[:10].mean(), per.omega_AI[-10:].mean()
    check("planted pattern returns: AI exposure higher at the top decile than the bottom", hi > lo)
    check("planted pattern returns: routine exposure higher at the bottom decile", per.omega_R[:10].mean() > per.omega_R[-10:].mean())
    wR, wAI, w = per.omega_R.values, per.omega_AI.values, per.wage.values
    a14 = ss.automation_schedule(wR, w, 0.362, 0.417); e14 = ss.eta_from_wages(w, a14)
    check("shift-share hits the 2014 capital share (eta-weighted)", abs(np.dot(a14, e14) - 0.417) < 1e-9)
    a48 = ss.ai_schedule(wAI, a14, e14, w, 0.472)
    check("AI shift-share hits the 2048 capital share (eta fixed)", abs(np.dot(a48, e14) - 0.472) < 1e-9)
    o1 = run_chain.main([T + "/percentiles.csv", T + "/out_default.json"])
    check("chain runs end to end (default switches)", True)
    check("capital share change is 5.5 p.p. in the AI scenario", abs(o1["ai_baseline"]["capital_share_pp"] - 5.5) < 1e-6)
    check("wage Gini falls under AI when exposure is planted at the top", o1["ai_baseline"]["wage_gini_pp"] < 0)
    check("wage Gini rises under automation when routine exposure is planted at the bottom", o1["automation"]["wage_gini_pp"] > 0)
    check("wealth Gini rises under AI (tails of the wealth distribution widen)", o1["ai_baseline"]["wealth_gini_pp"] > 0)
    check("wealth Gini rises under automation", o1["automation"]["wealth_gini_pp"] > 0)
    import gini
    check("wealth Gini does not depend on the human-wealth denominator (r_B - g or r_B)",
          abs(gini.wealth_gini(per.wage.values, np.full(100, .01), .1, .05, .5, .6, -.3) - gini.wealth_gini(per.wage.values, np.full(100, .01), .1, .065, .5, .6, -.3)) < 1e-9)
    o2 = run_chain.main([T + "/percentiles.csv", T + "/out_scale.json", "--Y", "7.3"])
    check("results do not depend on the output scale Y",
          all(abs(o1[s][k] - o2[s][k]) < 1e-6 for s in ("automation", "ai_baseline") for k in ("wage_gini_pp", "wealth_gini_pp", "output_pct", "mean_wage_pct")))
    for sw in (["--version", "wp"], ["--ai_rule", "wage"], ["--wealth", "effective"], ["--lam", "0.4"]):
        run_chain.main([T + "/percentiles.csv", T + "/out_sw.json"] + sw)
        check("chain runs with switch " + " ".join(sw), True)
    import occ_exposure
    sc = pd.DataFrame({"us_soc": ["a", "b", "c"], "aioe": [1.0, 3.0, 5.0], "rti": [0.0, 0.0, 1.0]})
    x = occ_exposure.build(sc, pd.DataFrame({"us_soc": ["a", "b", "c"], "isco08": [1, 1, 2]}),
                           pd.DataFrame({"isco08": [1, 2, 2], "occ": [10, 10, 20]}))
    check("occupation mapping averages over US codes, then over ISCO codes", list(x.aioe) == [3.5, 5.0])
except Exception as e:
    res["exception: " + type(e).__name__ + ": " + str(e)[:200]] = "failed"
for f in ("percentiles.csv", "out_default.json", "out_scale.json", "out_sw.json"):
    if os.path.exists(os.path.join(T, f)):
        os.remove(os.path.join(T, f))  # outputs of made-up files are not kept
with open(T + "/RESULT.txt", "w") as f:
    f.write("MADE UP, FOR EXECUTION ONLY: results as passed or failed, no numbers\n")
    for k, v in res.items():
        f.write(f"{v}\t{k}\n")
print(open(T + "/RESULT.txt").read())
