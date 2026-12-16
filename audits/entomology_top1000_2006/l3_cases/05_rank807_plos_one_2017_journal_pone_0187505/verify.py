"""Deterministic Verification Script: PLOS ONE (2017) 10.1371/journal.pone.0187505
Reconstructs exact implied sample sizes N = (SD/SE)^2, implied Treated Means = Control_Mean + Mean_Diff,
and implied ANOVA residual df = SS_within / MS_within from verbatim published SPSS tables S1 and S3.
"""


print("=== 1. S1 Table (SPSS Independent-Samples t-Test, Gut Bacteria qPCR) ===")
s1_rows = [
    ("3d Treated",    24, 0.0,         3.435222146, 0.701211784),
    ("3d No-treated", 24, 9.994870789, 1.334432036, 0.284501866),
    ("7d Treated",    24, 0.0,         2.054111780, 0.428311914),
    ("7d No-treated", 24, 14.20128263, 1.254220120, 0.273693268),
    ("11d Treated",   24, 0.0,         3.582786453, 0.731333222),
    ("11d No-treated",24, 14.83541765, 1.303851220, 0.271871773),
]
for lbl, printed_n, printed_mean, sd, se in s1_rows:
    true_n = (sd / se) ** 2
    mismatch = abs(round(true_n) - printed_n) > 0
    print(f"  {lbl:15s}: printed N={printed_n:2d} | exact (SD/SE)^2 = {true_n:9.6f} -> IMPLIED N={round(true_n):2d} {'[MISMATCH]' if mismatch else '[ok]'}")

# Check overwritten Treated Means via SPSS Mean Difference (Treated - No-treated)
s1_diffs = [
    ("3d",  9.994870789, -9.039774545, 0.0),
    ("7d",  14.20128263, -13.94301477, 0.0),
    ("11d", 14.83541765, -13.77594207, 0.0),
]
print("\n  Treated Mean Reconstruction (Control_Mean + SPSS_Mean_Difference):")
for day, ctrl_m, spss_diff, printed_tr in s1_diffs:
    true_tr = ctrl_m + spss_diff
    print(f"  {day:3s}: printed Treated Mean = {printed_tr:.1f} | IMPLIED Treated Mean = {true_tr:.6f} [CHECK INPUTS]")

print("\n=== 2. S3 Table (SPSS One-Way ANOVA, Day 3 AMP Gene Expression) ===")
s3_anova = [
    ("abaecin",      41.973, 44, 1.199),
    ("defensin1",    25.057, 44, 0.611),
    ("hymenoptaecin",193.606, 44, 5.233),
]
for gene, ss_w, printed_df, ms_w in s3_anova:
    true_df = ss_w / ms_w
    print(f"  {gene:14s}: printed Within df={printed_df} | SS_within/MS_within = {true_df:.4f} -> IMPLIED df={round(true_df)} (IMPLIED Total N={round(true_df)+4}, NOT 48!)")

if sum(round((sd/se)**2) != printed for _,printed,_,sd,se in s1_rows) != 4:
    raise ValueError("Unexpected number of sample size discrepancies")
if any(round(ss/ms) == df for _,ss,df,ms in s3_anova):
    raise ValueError("Expected differences in all three residual degrees of freedom")
print("Check transcriptions and assumptions before interpreting discrepancies.")
