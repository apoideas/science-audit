"""Draw selected referral checks from the rerunnable analyses."""

from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ento_audit.rechecks import report
from scripts.register import register

ROOT = Path("docs/manuscript/figures")
INK = "#14374b"
TEAL = "#007971"
RUST = "#ae411f"


def render():
    data = report()
    match = register("docs/publication/sources/E946.pdf")
    tests = sorted(data["tests"], key=lambda r: r["p"])
    fig, ax = plt.subplots(figsize=(8, 2.95), layout="constrained")
    ax.set_xscale("log")
    ax.set_xlim(0.001, 1)
    ax.axvline(0.05, color=RUST, ls="--")
    ax.set_xticks([0.001, 0.01, 0.05, 0.1, 1], ["0.001", "0.01", "0.05", "0.1", "1"])
    ax.set_yticks(
        range(len(tests)), [r["rank"] + "   " + r["test"] for r in tests], color=INK
    )
    for y, row in enumerate(tests):
        p = row["p"]
        ax.hlines(y, 0.001, 1, color="#dae7eb")
        ax.scatter(p, y, s=55, color=TEAL if p < 0.05 else INK)
        ax.text(
            1.045,
            y,
            f"{p:.4f}",
            ha="left",
            va="center",
            color=INK,
            transform=ax.get_yaxis_transform(),
        )
    ax.invert_yaxis()
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=8)
    fig.savefig(ROOT / "probability-checks.png", dpi=240)
    plt.close(fig)
    fig, (left, right) = plt.subplots(
        1, 2, figsize=(8, 2.65), layout="constrained", width_ratios=[1, 1.55]
    )
    left.imshow(match["strip_r"], vmin=0, vmax=1, cmap="PuBuGn")
    left.set_xticks(range(3), ["A", "B", "C"])
    left.set_yticks(range(3), ["A", "B", "C"])
    for y, row in enumerate(match["strip_r"]):
        for x, r in enumerate(row):
            left.text(
                x,
                y,
                f"{r:.3f}",
                ha="center",
                va="center",
                color="white" if r > 0.6 else INK,
            )
    left.set_title("E946    Strip correlations", color=INK, loc="left")
    a = data["area"]
    right.fill_between(a["minutes"], a["readings"], color="#d8eeec")
    right.vlines(a["minutes"], 0, a["readings"], color=TEAL, ls=":")
    right.plot(a["minutes"], a["readings"], "o-", color=TEAL)
    right.set_xticks(a["minutes"])
    right.set_ylim(0, 320)
    right.set_xlabel("Elapsed minutes")
    right.set_ylabel("Approximate reading")
    right.set_title("M513    Area by time interval", color=INK, loc="left")
    for x, y, v in zip(a["minutes"], a["minutes"][1:], a["segments"]):
        right.text((x + y) / 2, 75, f"{v:g}", ha="center", color=INK, fontsize=9)
    for ax in left, right:
        ax.spines[["right", "top"]].set_visible(False)
    fig.savefig(ROOT / "panel-checks.png", dpi=240)
    plt.close(fig)


if __name__ == "__main__":
    render()
