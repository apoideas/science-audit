"""Deterministic Verification Script: Journal of Pest Science (2013) 10.1007/s10340-013-0505-y
Verifies positive semidefiniteness (eigenvalues) of the EXACT verbatim 10x10 Table 4 correlation matrix
(p. 607) and checks the reported p-value (0.034) for Methomyl-Abamectin (r = -0.373, n = 14 populations).
"""
import math
import numpy as np
from scipy import stats

# Exact verbatim lower-triangle entries from Table 4 (J Pest Sci 2013, 86:599-609, p. 607)
# Order: Emamectin, Abamectin, Indoxacarb, Chlorfenapyr, Chlorpyrifos, Thiodicarb, Profenofos, Methomyl, Deltamethrin, Bifenthrin
lower = [
    [],
    [0.280],
    [0.240, 0.06],
    [0.235, -0.194, 0.267],
    [0.301, 0.516, -0.070, 0.116],
    [0.460, -0.083, 0.318, 0.374, 0.296],
    [0.207, 0.287, 0.306, 0.155, 0.054, -0.109],
    [0.517, -0.373, 0.282, 0.400, 0.304, 0.289, -0.357],
    [0.446, -0.022, 0.418, 0.498, 0.148, 0.804, 0.236, 0.683],
    [0.322, 0.146, 0.047, -0.017, 0.066, 0.474, 0.022, 0.432, 0.639],
]
R = np.eye(10)
for i, row in enumerate(lower):
    for j, val in enumerate(row):
        R[i, j] = val
        R[j, i] = val

eigs = np.linalg.eigvalsh(R)
print("Verbatim Table 4 Eigenvalues:", np.round(eigs, 4))
print(f"Minimum Eigenvalue = {eigs[0]:.4f} (MUST be >= 0 for ANY real correlation matrix!)")
if not (eigs[0] < -0.10):
    raise ValueError("Unexpected numerical result")

# Exact two-tailed p-value for Methomyl-Abamectin r = -0.373 (n = 14 field populations, df = 12)
r_ma, n = -0.373, 14
t_stat = r_ma * math.sqrt((n - 2) / (1 - r_ma ** 2))
p_two = 2 * stats.t.sf(abs(t_stat), df=n - 2)
print(f"Methomyl-Abamectin (r={r_ma}, n={n}): exact two-tailed p = {p_two:.4f} (Table 4 prints p = 0.034!)")
if not (p_two > 0.15):
    raise ValueError("Unexpected numerical result")
print("Check common-sample and two-sided test assumptions against the original analysis.")
