"""Check 5: shift_share.py and the sector block against MRR's own intermediate files (US, other authors).
Inputs: model_calibration/output/OMEGA_2000.dta, WAGEDIST_1980.dta, WAGEDIST_2014.dta and the shipped result
data_calibration_matlab_pi30.csv. Targets from MRR's do-file: labor share 0.655 (1980) and 0.572 (2014)."""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
import shift_share as ss, mrr_model as m
M = sys.argv[1] + "/model_calibration/output/"
om = pd.read_stata(M + "OMEGA_2000.dta").sort_values("qinc").omega_onet.values
w80 = pd.read_stata(M + "WAGEDIST_1980.dta").sort_values("qinc").ipums_hrwage.values
w14 = pd.read_stata(M + "WAGEDIST_2014.dta").sort_values("qinc").ipums_hrwage.values
c = pd.read_csv(M + "data_calibration_matlab_pi30.csv").sort_values("qinc")
a0 = np.full(100, 1 - 0.655)
af = ss.automation_schedule(om, w14, 1 - 0.655, 1 - 0.572)
eta = ss.eta_from_wages(w80, a0)
print(f"alpha_final: max abs diff {np.max(abs(af - c.alpha_final.values)):.2e} (ours mean {af.mean():.6f}, MRR {c.alpha_final.mean():.6f})")
print(f"eta_base: max abs diff {np.max(abs(eta - c.gamma_base.values)):.2e}")
R = 0.345 / 3
Yz = c.psi_z.values * 1.3 * R / (100 * c.gamma_base.values * (1 - c.alpha_base.values))
Y = Yz.mean(); print(f"Y backed out of MRR psi_z: {Y:.6f} (spread across percentiles {Yz.max() - Yz.min():.2e})")
psi, A = ss.psi_and_A(eta, a0, Y)
print(f"psi_z: max relative diff {np.max(abs(psi / c.psi_z.values - 1)):.2e}; A ours {A:.6f} MRR A_target {c.A_target.iloc[0]:.6f}")
P = m.params(nu=0.077, gamma=2, chi=0.066, lam=0.5); P["alpha"] = float(a0 @ eta)
P["rho"], s = m.calibrate_rho(0.115 - P["delta"], P, return_solution=True); o = m.outcomes(m.solve(P, s), P)
b = m.sector_block(a0, eta, psi, A, o["r_k"], np.full(100, 0.01), P)
print(f"sector block at the 1980 steady state: K/Y {b['k_hour'] / b['y_hour']:.4f} (target 3), y_hour {b['y_hour']:.6f} vs Y {Y:.6f}")
