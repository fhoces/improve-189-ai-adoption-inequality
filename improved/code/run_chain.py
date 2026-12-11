"""The chain of Table 2: automation (1980 to 2014) and AI baseline (2014 to 2048), steady state against
steady state. Input: the 100-row percentile file of was_prep.py. Output: a table of the Table 2 rows.

Switches: --version oct (October 2026 Table 1: capital shares 0.362, 0.417, 0.472, rho calibrated to
rK = alpha/3 - delta) or wp (working paper Table 1: rho fixed at 1 percent, same capital shares, which the
working paper does not print); --lam (credit limit, unprinted, MRR's 1/2); --ai_rule eta|wage (see
shift_share.ai_schedule); --wealth financial|effective; --Y output per hour (scale; 1 by default).
"""
import io, argparse, os, sys, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
import mrr_model as m, shift_share as ss, gini


def scenario(alpha_z0, alpha_zf, eta, Y, P, rho_fixed=None):
    Z = len(eta); ell = np.full(Z, 1 / Z)
    psi, A = ss.psi_and_A(eta, alpha_z0, Y)
    P0 = dict(P); P0["alpha"] = float(np.dot(alpha_z0, eta))
    if rho_fixed is None:
        P0["rho"], s0 = m.calibrate_rho(P0["alpha"] / 3 - P0["delta"], P0, return_solution=True)
        s0 = m.solve(P0, s0)
    else:
        P0["rho"] = rho_fixed; s0 = m.solve(P0)
    Pf = dict(P0); Pf["alpha"] = float(np.dot(alpha_zf, eta)); sf = m.solve(Pf, s0)
    res = {}
    for tag, Pt, s, az in (("0", P0, s0, alpha_z0), ("f", Pf, sf, alpha_zf)):
        o = m.outcomes(s, Pt); b = m.sector_block(az, eta, psi, A, o["r_k"], ell, Pt)
        res[tag] = dict(o, **b, wage_gini=gini.wage_gini(b["w_z"], ell),
                        wealth_gini=gini.wealth_gini(b["w_z"], ell, Pt["chi"], o["r_b"] - Pt["g"], o["invzetaH"],
                                                     o["invzetaP"], o["invzetaN"], concept=P["wealth"]))
    r0, rf = res["0"], res["f"]
    return {"wage_gini_pp": 100 * (rf["wage_gini"] - r0["wage_gini"]),
            "wealth_gini_pp": 100 * (rf["wealth_gini"] - r0["wealth_gini"]),
            "capital_share_pp": 100 * (Pf["alpha"] - P0["alpha"]),
            "output_pct": 100 * (rf["y_hour"] / r0["y_hour"] - 1),
            "mean_wage_pct": 100 * (rf["w_z"].mean() / r0["w_z"].mean() - 1),
            "rho": P0["rho"], "kappa0": r0["kappa"], "invzetaP0": r0["invzetaP"],
            "wage_gini0": r0["wage_gini"], "wealth_gini0": r0["wealth_gini"]}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("percentiles"); ap.add_argument("out")
    ap.add_argument("--version", default="oct", choices=["oct", "wp"])
    ap.add_argument("--lam", type=float, default=0.5)
    ap.add_argument("--ai_rule", default="eta", choices=["eta", "wage"])
    ap.add_argument("--wealth", default="financial", choices=["financial", "effective"])
    ap.add_argument("--Y", type=float, default=1.0)
    a = ap.parse_args(argv)
    d = pd.read_csv(a.percentiles).sort_values("pct")  # output of was_prep.py, no test header
    wR, wAI, wage = d.omega_R.values, d.omega_AI.values, d.wage.values
    a80, a14, a48 = 0.362, 0.417, 0.472
    P = m.params(nu=0.06, gamma=2.0, chi=0.10, lam=a.lam); P["wealth"] = a.wealth
    rho80 = rho14 = None
    if a.version == "wp":
        rho80 = rho14 = 0.01
    az80 = np.full(len(d), a80)
    az14 = ss.automation_schedule(wR, wage, a80, a14)
    eta80 = ss.eta_from_wages(wage, az80)   # one wage distribution for both scenarios (choice)
    eta14 = ss.eta_from_wages(wage, az14)
    az48 = ss.ai_schedule(wAI, az14, eta14, wage, a48, rule=a.ai_rule)
    out = {"automation": scenario(az80, az14, eta80, a.Y, P, rho80),
           "ai_baseline": scenario(az14, az48, eta14, a.Y, P, rho14),
           "switches": vars(a)}
    json.dump(out, open(a.out, "w"), indent=1, default=float)
    return out


if __name__ == "__main__":
    main()
