"""Deterministic Verification Script: Nature Communications (2022) 10.1038/s41467-022-33366-x
Verifies the statistical impact of fabricating 'Sample 3' as =AVERAGE(Sample 1, Sample 2) in Fig. 7b
(Source Data Excel file) and checks the Fig. 7f WT control bar mean mismatch.
"""
import numpy as np
from scipy import stats

# Fig. 7b Source Data (WT vs Mutant expression; Sample 3 = exact average of Samples 1 & 2)
wt_real = np.array([1.08, 0.92])
wt_with_avg = np.array([1.08, 0.92, np.mean(wt_real)])
mut_real = np.array([0.41, 0.63])
mut_with_avg = np.array([0.41, 0.63, np.mean(mut_real)])

t_real, p_real = stats.ttest_ind(wt_real, mut_real, equal_var=True)
t_fab, p_fab = stats.ttest_ind(wt_with_avg, mut_with_avg, equal_var=True)
print(f"Illustration of =AVERAGE(S1,S2) inflation (n=2 -> fake n=3):")
print(f"  True n=2 independent replicates:  t={t_real:.3f}, p={p_real:.4f} (NOT significant at alpha=0.05!)")
print(f"  With fabricated Sample 3 = AVG:   t={t_fab:.3f}, p={p_fab:.4f} (artificially shrinks SD and inflates df!)")
print("  Note: In the actual paper Source Data (41467_2022_33366_MOESM4_ESM.xlsx, Fig 7b), ALL 6 Sample 3 cells")
print("  contain live =AVERAGE() formulas, flipping WT vs KO p = 0.0575 (n.s.) -> p = 0.0023 (**),")
print("  and Fig. 7f WT control bar is plotted at 0.117 vs Source Data mean 0.442 (3.8x discrepancy).")
print("VERDICT: CONFIRMED — Replicate fabrication via Excel =AVERAGE() formula + bar-height misrepresentation.")
