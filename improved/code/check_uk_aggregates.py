"""Check 2: UK aggregate steady states with the parameters printed in Table 1 of the October 2026 version.

Needs no survey data: the aggregate block depends only on the aggregate capital share.
Printed targets (OCT Table 1, PDF page 22): rho 1.8% (1980) and 3.0% (2014) for rK 7.1% and 8.9%,
rK = alpha/(K/Y) - delta with K/Y = 3; chi 10% and nu 6% target kappa_1980 = 1.35 and 1/zeta_1980 = 0.46.
Unprinted: lambda (credit limit), taken from MRR (1/2). Switch: --lam.
"""
import sys, argparse
sys.path.insert(0, __import__("os").path.dirname(__file__))
import mrr_model as m

ap = argparse.ArgumentParser(); ap.add_argument("--lam", type=float, default=0.5)
ap.add_argument("--gamma", type=float, default=2.0); a = ap.parse_args()
rows = []
for year, alpha in [(1980, 0.362), (2014, 0.417), (2048, 0.472)]:
    P = m.params(nu=0.06, gamma=a.gamma, chi=0.10, lam=a.lam)
    P["alpha"] = alpha
    rk_target = alpha / 3 - P["delta"]
    P["rho"], s = m.calibrate_rho(rk_target, P, return_solution=True)
    o = m.outcomes(m.solve(P, s), P)
    rows.append((year, alpha, rk_target, P["rho"], o["r_k"], o["kappa"], o["invzetaP"]))
    print(f"{year} alpha {alpha:.3f} rK_target {rk_target:.4f} rho_calibrated {P['rho']:.4f} rK {o['r_k']:.4f} kappa {o['kappa']:.4f} invzetaP {o['invzetaP']:.4f}")
# the AI scenario holds rho at its 2014 value and moves alpha to 0.472
P = m.params(nu=0.06, gamma=a.gamma, chi=0.10, lam=a.lam); P["alpha"] = 0.417
P["rho"], s0 = m.calibrate_rho(0.417 / 3 - 0.05, P, return_solution=True); s0 = m.solve(P, s0)
Pf = dict(P); Pf["alpha"] = 0.472; of = m.outcomes(m.solve(Pf, s0), Pf)
print(f"AI scenario at rho(2014): rK_2048 {of['r_k']:.4f} kappa_2048 {of['kappa']:.4f} invzetaP_2048 {of['invzetaP']:.4f}")
