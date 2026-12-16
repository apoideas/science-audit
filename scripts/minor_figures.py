"""Draw comparable registry profiles, with a separate scale for each citation pair."""

from functools import lru_cache
from pathlib import Path
import html
import re
from matplotlib import get_data_path
from PIL import Image, ImageDraw, ImageFont, PngImagePlugin
from ento_audit.minor import census, fingerprint
from ento_audit.analysis import ROUTES
from ento_audit.fulltext import inspected, ledger, locator, VERSIONS, probabilities

FIGURES = Path("docs/manuscript/figures")
S = 3
INK = "#102C40"
TEAL = "#007771"
RUST = "#B8421A"
SLATE = "#496375"


@lru_cache(maxsize=64)
def font(size, bold):
    filename = "DejaVuSans" + ("-Bold" if bold else "") + ".ttf"
    return ImageFont.truetype(
        str(Path(get_data_path()) / "fonts/ttf" / filename), size * S
    )


def draw(key, r, entry, destination):
    im = Image.new("RGB", (720 * S, 173 * S), "white")
    pen = ImageDraw.Draw(im)

    def rect(x, y, w, h, c):
        pen.rectangle((x * S, y * S, (x + w) * S - 1, (y + h) * S - 1), fill=c)

    def label(x, y, text, size=11, color=INK, bold=False, align="lm"):
        pen.text(
            (x * S, y * S), str(text), font=font(size, bold), fill=color, anchor=align
        )

    title = " ".join(html.unescape(re.sub(r"<[^>]+>", "", r["title"])).split())
    rect(0, 0, 720, 40, INK)
    for size in range(12, 8, -1):
        lines = []
        for word in title.split():
            if (
                lines
                and pen.textlength(lines[-1] + " " + word, font=font(size, True))
                < 690 * S
            ):
                lines[-1] += " " + word
            else:
                lines.append(word)
        if len(lines) <= 2:
            break
    if len(lines) > 2 or any(
        pen.textlength(t, font=font(size, True)) > 690 * S for t in lines
    ):
        raise ValueError(key)
    for i, line in enumerate(lines):
        label(12, 20 + (i - (len(lines) - 1) / 2) * 16, line, size, "white", True)
    rect(0, 40, 720, 99, "#EFF5F6")
    rect(386, 48, 1, 82, "#B7C9CF")
    n = r["peer_count"]
    label(12, 56, f"Citations   /   {r['year']} cohort peers (n = {n})", 11, INK, True)
    top = max(1, r["citations"], r["peer_median"])
    for i, (k, v, c) in enumerate(
        [(key, r["citations"], TEAL), ("Median", r["peer_median"], SLATE)]
    ):
        y = 85 + 29 * i
        label(12, y, k, 11, c, True)
        rect(77, y - 6, 215, 12, "#DDE8EA")
        if v:
            rect(77, y - 6, 215 * v / top, 12, c)
        label(370, y, f"{v:,.1f}".removesuffix(".0"), 11, c, True, "rm")
    label(401, 56, "Last stage", 10, INK, True)
    label(492, 56, "Numerical evidence level", 10, INK, True)
    for j in range(4):
        label(513 + j * 54, 72, j, 10, SLATE, True, "mm")
    for i, stage in enumerate(("Initial", "2A", "2B")):
        y = 87 + 19 * i
        label(401, y, stage, 10, INK, True)
        for j, v in enumerate(r["matrix"][i]):
            x = 513 + j * 54
            chosen = i == ROUTES.index(r["stage"]) and j == r["level"]
            rect(x - 25, y - 8, 50, 17, RUST if chosen else "#D7E8E9" if v else "white")
            label(x, y, v, 10, "white" if chosen else INK if v else SLATE, True, "mm")
    source = entry["source"]
    rect(0, 139, 720, 34, "#DFEBEB")
    label(12, 156, VERSIONS[source["version"]], 12, INK, True)
    for j, issue in enumerate(entry["issues"]):
        x = 205 + 255 * j
        status = issue["status"]
        rect(x, 146, 3, 20, RUST if status == "unresolved" else TEAL)
        label(
            x + 10,
            156,
            f"{j + 1}  {status.capitalize()}   /   {locator(inspected(entry, issue), issue['locator'])}",
            12,
            INK,
            True,
        )
    metadata = PngImagePlugin.PngInfo()
    metadata.add_text("ReviewSHA256", fingerprint(entry))
    metadata.add_text("ContextSHA256", fingerprint(r))
    metadata.add_text("Title", title)
    im.save(destination, pnginfo=metadata, dpi=(300, 300))


def probability_plot(report):
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    fig, ax = plt.subplots(figsize=(9.5, 4.9), layout="constrained")
    rows = report["tests"]
    ax.set_xscale("log")
    ax.set_xlim(1e-34, 2)
    ticks = [1e-32, 1e-24, 1e-16, 1e-8, 1e-4, 1]
    ax.set_xticks(ticks, ["1e−32", "1e−24", "1e−16", "1e−8", "1e−4", "1"])
    ax.axvline(report["alpha"], ls="--", color=SLATE, lw=1)
    ax.set_ylim(len(rows) - 0.5, -1.5)
    ax.set_yticks(
        range(len(rows)),
        [f"{r['rank']}    F({r['df'][0]}, {r['df'][1]}) = {r['F']}" for r in rows],
    )
    for i, row in enumerate(rows):
        x, y = float(row["reported"]), row["upper_tail"]
        ax.plot([x, y], [i, i], color="#9DB5BB", lw=2)
        ax.scatter([x], [i], color=RUST, marker="s", s=39, zorder=3)
        ax.scatter([y], [i], color=TEAL, marker="o", s=27, zorder=4)
        for col, value, color in [
            (1.03, row["reported"], RUST),
            (1.22, f"{y:.3g}", TEAL),
        ]:
            ax.text(
                col,
                i,
                value,
                color=color,
                transform=ax.get_yaxis_transform(),
                va="center",
                fontsize=10,
            )
    for x, label, color in [(1.03, "Printed", RUST), (1.22, "Upper tail", TEAL)]:
        ax.text(
            x,
            -1,
            label,
            color=color,
            transform=ax.get_yaxis_transform(),
            va="center",
            weight="bold",
        )
    ax.set_xlabel("Probability on a logarithmic scale", color=INK)
    ax.tick_params(length=0, colors=INK, pad=6)
    ax.spines[:].set_visible(False)
    ax.grid(axis="y", color="#E5EBEE")
    ax.legend(
        handles=[
            Line2D([], [], marker=m, linestyle="", color=c, label=t)
            for m, c, t in [("s", RUST, "Printed"), ("o", TEAL, "Recomputed")]
        ],
        loc="upper left",
        ncol=2,
        frameon=False,
        borderaxespad=0,
    )
    fig.savefig(
        FIGURES / "tails.png",
        dpi=220,
        bbox_inches="tight",
        pad_inches=0.12,
        metadata={"TestsSHA256": fingerprint(report)},
    )
    plt.close(fig)


def render():
    checks = ledger()
    probability_plot(probabilities(checks))
    for key, row in census()["contexts"].items():
        draw(key, row, checks[key], FIGURES / f"minor-{key.lower()}.png")


if __name__ == "__main__":
    render()
