"""Illustrate the consequence of counting an average as an independent observation."""
import numpy as np
from scipy import stats

# Illustrative values (WT vs Mutant expression; Sample 3 = exact average of Samples 1 & 2)
wt_real = np.array([1.08, 0.92])
wt_with_avg = np.array([1.08, 0.92, np.mean(wt_real)])
mut_real = np.array([0.41, 0.63])
mut_with_avg = np.array([0.41, 0.63, np.mean(mut_real)])

t_real, p_real = stats.ttest_ind(wt_real, mut_real, equal_var=True)
t_fab, p_fab = stats.ttest_ind(wt_with_avg, mut_with_avg, equal_var=True)
if not p_fab < 0.05 < p_real:
    raise ValueError("Expected the illustrative comparison to cross 0.05")
print(f"Two observations per group p={p_real:.5f}. Including each mean p={p_fab:.5f}.")
print("Illustration only. No workbook or figure was inspected.")
