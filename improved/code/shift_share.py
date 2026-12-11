"""Sector capital shares by income percentile (the shift-share of Section 4.2), sector weights eta_z,
labor productivity psi_z and the productivity term A.

Translated from MRR's "obtain alpha schedule and calibration.do" (other authors, public) and adapted to
the UK paper: base year 1980 with a uniform alpha (MRR), automation 1980 to 2014 apportioned by routine
exposure, then AI 2014 to 2048 apportioned by AI exposure from the 2014 schedule.
"""
import numpy as np
from scipy.optimize import brentq


def automation_schedule(omega_R, wage, alpha_base, alpha_target):
    """MRR do-file part 1: 1/(1-alpha_z) = omega_z (agg - 1/beta_b) + 1/beta_b, with the adjustment
    factor = wage-weighted mean of omega. Starts from a uniform alpha_base."""
    beta_b = 1 - alpha_base; beta_t = 1 - alpha_target
    adj = np.average(omega_R, weights=wage)
    agg = (1 / beta_t - 1 / beta_b) / adj + 1 / beta_b
    inv = omega_R * (agg - 1 / beta_b) + 1 / beta_b
    return 1 - 1 / inv


def ai_schedule(omega_AI, alpha_start, eta, wage, alpha_target, rule="eta"):
    """Shift-share from a non-uniform start: 1/(1-a_z,T) - 1/(1-a_z,0) = omega_z * D.
    rule "eta": D solved so that the eta-weighted alpha (eta fixed at the start, as in the paper's
    baseline AI scenario and in MRR's code) equals alpha_target.
    rule "wage": MRR's closed form, D = (1/(1-target) - 1/(1-start agg)) / wage-weighted mean omega."""
    inv0 = 1 / (1 - alpha_start)
    if rule == "wage":
        a0 = float(np.dot(alpha_start, eta))
        D = (1 / (1 - alpha_target) - 1 / (1 - a0)) / np.average(omega_AI, weights=wage)
    else:
        f = lambda D: float(np.dot(1 - 1 / (inv0 + omega_AI * D), eta)) - alpha_target
        D = brentq(f, 0.0, 100.0)
    return 1 - 1 / (inv0 + omega_AI * D)


def eta_from_wages(wage, alpha_z):
    """MRR do-file part 3: eta_z = w_z / (1 - alpha_z), normalized to sum to one."""
    e = wage / (1 - alpha_z)
    return e / e.sum()


def psi_and_A(eta, alpha_z, Y, KtoY=3.0, cost_saving=0.30):
    """MRR do-file part 3: psi_z = (w_z / R) / (1 + cost saving), R = alpha / (K/Y), and A so that the
    model's output per hour equals Y at K/Y. Generalized from eta*beta to eta*(1 - alpha_z) because the
    2014 schedule is not uniform. With ell_z = 1/Z."""
    Z = len(eta); alpha = float(np.dot(alpha_z, eta))
    w = Z * eta * (1 - alpha_z) * Y
    R = alpha / KtoY
    psi = (w / R) / (1 + cost_saving)
    lnL = float(np.sum(eta * (1 - alpha_z) * np.log((1 / Z) * psi / (eta * (1 - alpha_z)))))
    A = Y ** (1 - alpha) * (KtoY / alpha) ** (-alpha) * np.exp(-lnL)
    return psi, A
