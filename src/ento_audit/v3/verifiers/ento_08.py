"""Conditional SD bound for nonnegative observations with sample size three."""
import math

mean, sd, n = 0.01, 0.17, 3
# Allow half a unit of rounding in the last displayed digit of both quantities.
upper = (mean + 0.005) * math.sqrt(n)
if sd - 0.005 <= upper:
    raise ValueError("Reported spread may satisfy the bound")
print(f"Assuming nonnegative values and n=3, even allowing rounding, SD <= {upper:.5f}.")
print("Check units and whether the displayed spread denotes sample SD.")
