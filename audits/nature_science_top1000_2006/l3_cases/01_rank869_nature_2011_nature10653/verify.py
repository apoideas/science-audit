"""Deterministic Verification Script: Nature (2011) 10.1038/nature10653
"Alternatively activated macrophages produce catecholamines to sustain adaptive thermogenesis"
Verifies chimeric cross-analyte splicing (Cols 1-3 copied from Noradrenaline, Cols 4-5 copied from Adrenaline)
with targeted +/-0.01 digit perturbations in Quadriceps Dopamine (Supplementary Table 3, NIHMS332755-supplement-1.pdf p. 3).
"""
import numpy as np

# Verbatim Quadriceps [pg / ug protein] Mean +/- SEM from Supplementary Table 3 (5 genotype columns)
cols = ["WT", "IL4/IL13-/-", "STAT6-/-", "IL4Ra L/L", "IL4Ra L/L LysMCre"]

norad_22 = [(0.37, 0.33), (0.66, 0.65), (0.79, 0.47), (2.87, 0.80), (1.80, 0.94)]
norad_4  = [(0.43, 0.08), (0.51, 0.29), (0.64, 0.41), (1.27, 0.82), (1.13, 0.61)]

adren_22 = [(2.21, 0.91), (2.65, 0.80), (2.73, 1.06), (0.74, 0.55), (0.88, 0.89)]
adren_4  = [(0.92, 0.25), (0.64, 0.16), (1.03, 0.55), (0.24, 0.11), (0.62, 0.41)]

dopa_22  = [(0.37, 0.33), (0.66, 0.65), (0.79, 0.47), (0.75, 0.55), (0.89, 0.89)]
dopa_4   = [(0.44, 0.07), (0.50, 0.28), (0.21, 0.11), (0.24, 0.11), (0.62, 0.42)]

print("=== Quadriceps Dopamine vs. Chimeric Source (Cols 1-3: Noradrenaline | Cols 4-5: Adrenaline) ===")
exact_matches = 0
pm01_matches = 0
for temp, dopa, norad, adren in [("22C", dopa_22, norad_22, adren_22), ("4C ", dopa_4, norad_4, adren_4)]:
    for i, c in enumerate(cols):
        src_name = "Noradrenaline" if i < 3 else "Adrenaline"
        src = norad[i] if i < 3 else adren[i]
        dm = round(dopa[i][0] - src[0], 4)
        ds = round(dopa[i][1] - src[1], 4)
        if dm == 0.0 and ds == 0.0:
            tag = "EXACT IDENTICAL"
            exact_matches += 1
        elif abs(dm) <= 0.0101 and abs(ds) <= 0.0101:
            tag = f"PERTURBED ({dm:+.2f}, {ds:+.2f})"
            pm01_matches += 1
        else:
            tag = f"DISTINCT ({dm:+.2f}, {ds:+.2f})"
        print(f"  {temp} | {c:17s} | Dopa={dopa[i][0]:.2f}+/-{dopa[i][1]:.2f} | {src_name:13s}={src[0]:.2f}+/-{src[1]:.2f} -> {tag}")

print(f"\nSummary: {exact_matches}/10 cells EXACTLY IDENTICAL + {pm01_matches}/10 cells shifted by exact +/-0.01 = {exact_matches + pm01_matches}/10 chimeric matches!")
assert exact_matches == 4 and pm01_matches == 5

# Check whether ANY single multiplicative scaling factor k in [0.95, 1.05] can explain Cohort 1 (4C):
# 0.43 -> 0.44 requires k > 1.01, whereas 0.08 -> 0.07 and 0.51 -> 0.50 require k < 0.99 -> IMPOSSIBLE!
ks = np.linspace(0.90, 1.10, 20001)
valid_k = [
    k for k in ks
    if round(0.43 * k, 2) == 0.44 and round(0.08 * k, 2) == 0.07
    and round(0.51 * k, 2) == 0.50 and round(0.29 * k, 2) == 0.28
]
print(f"Valid multiplicative scaling factors k in [0.90, 1.10] for 4C Cohort 1: {len(valid_k)} (MATHEMATICALLY IMPOSSIBLE)")
assert len(valid_k) == 0

# Notice impossible non-negative SEM > Mean in Adrenaline 22C LysMCre (0.88 +/- 0.89) -> shifted +0.01 to 0.89 +/- 0.89 in Dopamine!
print("VERDICT: CONFIRMED — Chimeric cross-analyte splicing (9/10 cells) with manual +/-0.01 digit perturbations across Noradrenaline & Adrenaline into Quadriceps Dopamine.")
