"""Check 1: the translation on MRR's own US calibration against the Octave re-run of census row 568."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, __import__("os").path.dirname(__file__))
import mrr_model as m

MRR = sys.argv[1]  # .../replication_july_2022_ecma
d = pd.read_csv(MRR + "/numerical_analysis/Data/data_calibration_matlab_pi30.csv")
eta = d.gamma_base.values / d.gamma_base.sum()  # MRR keep 1980 etas throughout (line 66 to 67)
P = m.params(nu=0.077, gamma=2, chi=0.066, lam=0.5)  # binding=0 baseline, lines 38 to 41
P["alpha"] = float(d.alpha_base.values @ eta)
rk_target = d.R_target.iloc[0] - P["delta"]
P["rho"] = m.calibrate_rho(rk_target, P)
s0 = m.solve(P); o0 = m.outcomes(s0, P)
Pf = dict(P); Pf["alpha"] = float(d.alpha_final.values @ eta)
sf = m.solve(Pf, s0); of = m.outcomes(sf, Pf)
print(f"rho {P['rho']:.6f} alpha0 {P['alpha']:.4f} alphaf {Pf['alpha']:.4f}")
print(f"invzetaP_ss0 {o0['invzetaP']:.4f} invzetaP_ssf {of['invzetaP']:.4f} kappa_ss0 {o0['kappa']:.4f} kappa_ssf {of['kappa']:.4f}")
