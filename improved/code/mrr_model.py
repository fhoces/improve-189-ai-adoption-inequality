"""Steady state of the household block of Moll, Rachel and Restrepo (2022), translated to Python.

Source (other authors, public): MRR package, numerical_analysis/code/equations_v10.m,
calibration_routine_v10.m and numerical_exercise_v10.m (lines 89 to 196). Variable names follow MRR.
Everything here depends on the aggregate capital share only, not on the sector detail.
"""
import numpy as np
from scipy.optimize import fsolve


def equations(guess, P):
    """equations_v10.m: three conditions in log k, b_h, log(r_b - g)."""
    k = np.exp(guess[0]); b_h = guess[1]; r_b = P["g"] + np.exp(guess[2])
    r_k = (P["alpha"] / (1 - P["alpha"])) * (r_b - P["g"]) / k - P["delta"]
    kap = max(0.0, min(1 / P["lambda"], (r_k - r_b) / P["gamnu"]))
    x_e = k + (P["govbonds"] - b_h) + P["chi"]
    x_h = b_h + (1 - P["chi"])
    r_bar = kap * r_k + (1 - kap) * r_b
    r_W = r_bar + 0.5 * (P["sigma"] - 1) * kap ** 2 * P["gamnu"]
    return [
        (1 / P["sigma"]) * (r_W - P["rho"] - P["g"] * P["sigma"]) * x_e - P["p"] * (k + (P["govbonds"] - b_h)),
        kap * x_e - k,
        (1 / P["sigma"]) * (r_b - P["rho"] - P["sigma"] * P["g"]) * x_h - P["p"] * b_h,
    ]


def initial_guess(P):
    return np.array([
        np.log((P["alpha"] / (1 - P["alpha"])) / (P["delta"] + P["rho"] + P["sigma"] * P["g"])),
        P["govbonds"],
        np.log(P["rho"] + (P["sigma"] - 1) * P["g"]),
    ])


def solve(P, guess=None):
    g0 = initial_guess(P) if guess is None else guess
    sol, info, ier, msg = fsolve(lambda x: equations(x, P), g0, xtol=1e-12, full_output=True)
    if max(abs(np.array(equations(sol, P)))) >= 1e-4:
        raise RuntimeError("steady state not solved: " + msg)
    return sol


def calibrate_rho(r_target, P, N=1000, return_solution=False):
    """calibration_routine_v10.m: grid of rho, pick the one whose r_k is closest to r_target."""
    P = dict(P)
    grid = np.linspace(0, r_target - P["sigma"] * P["g"], N)
    rk = np.zeros(N); sol = None; sols = []
    for n, rho in enumerate(grid):
        P["rho"] = rho
        sol = solve(P, None if n == 0 else sol)
        sols.append(sol)
        k = np.exp(sol[0]); rb = P["g"] + np.exp(sol[2])
        rk[n] = (P["alpha"] / (1 - P["alpha"])) * (rb - P["g"]) / k - P["delta"]
    i = int(np.argmin(abs(rk - r_target)))
    if return_solution:
        return grid[i], sols[i]
    return grid[i]


def outcomes(sol, P):
    """numerical_exercise_v10.m lines 117 to 145: returns, portfolio, Pareto exponents."""
    k = np.exp(sol[0]); b_h = sol[1]; r_b = P["g"] + np.exp(sol[2])
    r_k = (P["alpha"] / (1 - P["alpha"])) * (r_b - P["g"]) / k - P["delta"]
    kap = min(1 / P["lambda"], (r_k - r_b) / P["gamnu"])
    r_bar = kap * r_k + (1 - kap) * r_b
    r_w = r_bar + 0.5 * (P["sigma"] - 1) * P["gamnu"] * kap ** 2
    nu = P["nu"]
    muI = (r_w - P["rho"]) / P["sigma"] - P["g"] - 0.5 * nu ** 2 * kap ** 2
    muH = (r_b - P["rho"]) / P["sigma"] - P["g"]
    root = np.sqrt(muI ** 2 + 2 * nu ** 2 * kap ** 2 * P["p"])
    return dict(k_norm=k, b_h=b_h, r_b=r_b, r_k=r_k, kappa=kap, r_bar=r_bar, r_w=r_w,
                invzetaH=muH / P["p"], invzetaP=(muI + root) / (2 * P["p"]),
                invzetaN=(muI - root) / (2 * P["p"]), kappanu=kap * nu)


def params(nu, gamma, chi, lam, sigma=2.0, g=0.015, p=0.045, delta=0.05, govbonds=0.0, rho=0.0):
    return dict(nu=nu, gamnu=gamma * nu ** 2, chi=chi, **{"lambda": lam}, sigma=sigma, g=g, p=p,
                delta=delta, govbonds=govbonds, rho=rho)


def sector_block(alpha_z, eta_z, psi_z, A, r_k, ell_z, P):
    """numerical_exercise_v10.m lines 128 to 133: capital, output and wages per hour by sector."""
    alpha = float(np.dot(alpha_z, eta_z))
    Lwtd = np.prod((psi_z * ell_z / (eta_z * (1 - alpha_z))) ** (eta_z * (1 - alpha_z)))
    k_hour = alpha * (A * Lwtd / (r_k + P["delta"])) ** (1 / (1 - alpha))
    y_hour = A * ((k_hour / alpha) ** alpha) * Lwtd
    w_z = eta_z * (1 - alpha_z) * y_hour / ell_z
    return dict(alpha=alpha, k_hour=k_hour, y_hour=y_hour, w_z=w_z)
