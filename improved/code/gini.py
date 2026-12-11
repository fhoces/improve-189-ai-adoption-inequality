"""Gini coefficients of the model's wage and wealth distributions.

Neither version of the paper prints a formula. Wages: one value per percentile sector, equal mass.
Wealth: effective wealth x = financial wealth + human wealth h_z, h_z = w_z / (r_B - g) (MRR appendix B,
proof of Lemma A2, transfers T = 0); entry at zero financial wealth, x = h_z. Normalized x / h_z is Pareto
above 1 with tail invzetaH for non-investors (share 1-chi) and double Pareto around 1 with tails invzetaP
(above) and invzetaN (below) for investors (share chi), as in MRR's income_quantiles_v10.m. Financial wealth
a = x - h_z. The Gini does not depend on the common factor in h_z. Switch concept="financial" or "effective".
The argument r_H of wealth_gini is the denominator of h_z (r_B - g).
Each distribution is cut into n equal-probability cells, each cell carried at its exact mean.
"""
import numpy as np


def weighted_gini(v, w):
    o = np.argsort(v, kind="mergesort"); v = np.asarray(v, float)[o]; w = np.asarray(w, float)[o]
    w = w / w.sum(); mu = float(np.dot(v, w)); C = np.cumsum(w)
    return float(np.dot(w * v, 2 * C - w) / mu - 1)


def _power_cell_means(u, b, scale):
    """Cell means of x(u) = scale * (1-u)^(-b) on cells u[i-1]..u[i] (b < 1)."""
    s = (1 - u) ** (1 - b)
    return scale * (s[:-1] - s[1:]) / ((1 - b) * np.diff(u))


def pareto_cells(xmin, invzeta, n):
    u = np.linspace(0, 1, n + 1)
    return _power_cell_means(u, invzeta, xmin)


def double_pareto_cells(invzetaP, invzetaN, n):
    """Normalized x with density c x^(-1/invzetaN-1) on (0,1) and c x^(-1/invzetaP-1) above 1."""
    F1 = -invzetaN / (invzetaP - invzetaN)
    u = np.linspace(0, 1, n + 1); out = np.empty(n)
    lo = u <= F1
    for i in range(n):
        a, b = u[i], u[i + 1]
        parts = []
        if a < F1:  # x = (u/F1)^(-invzetaN), mean over [a, min(b,F1)]
            bb = min(b, F1); e = 1 - invzetaN
            parts.append(F1 * ((bb / F1) ** e - (a / F1) ** e) / e)
        if b > F1:  # x = ((1-u)/(1-F1))^(-invzetaP), mean over [max(a,F1), b]
            aa = max(a, F1); e = 1 - invzetaP; G = 1 - F1
            parts.append(G * (((1 - aa) / G) ** e - ((1 - b) / G) ** e) / e)
        out[i] = sum(parts) / (b - a)
    return out


def wealth_gini(w_z, ell_z, chi, r_H, invzetaH, invzetaP, invzetaN, n=4000, concept="financial"):
    hh = pareto_cells(1.0, invzetaH, n)       # x / (w_z / r_H) for non-investors
    inv = double_pareto_cells(invzetaP, invzetaN, n)
    vals, wts = [], []
    for wz, l in zip(w_z, ell_z):
        h = wz / r_H
        for cells, share in ((hh, 1 - chi), (inv, chi)):
            x = cells * h
            vals.append(x - h if concept == "financial" else x)
            wts.append(np.full(n, l * share / n))
    return weighted_gini(np.concatenate(vals), np.concatenate(wts))


def wage_gini(w_z, ell_z):
    return weighted_gini(w_z, ell_z)
