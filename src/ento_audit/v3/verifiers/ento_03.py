"""Binomial illustration for three unadjusted counts with denominator 20."""
import math
from statistics import stdev

population_sd = 100 * math.sqrt(0.5 * 0.5 / 20)
sample_sd = stdev([50, 50, 50])
step_sd = stdev([50, 50, 55])
if sample_sd != 0 or not math.isclose(step_sd, 5 / math.sqrt(3)):
    raise ValueError("Unexpected sample spread")
print(f"At p=0.5 the population SD is {population_sd:.2f} percentage points.")
print(f"Three identical counts yield SD zero. Changing one count by one gives SD {step_sd:.3f}.")
print("Model illustration only. Check original denominators and transformations independently.")
