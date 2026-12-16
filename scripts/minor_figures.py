"""Draw comparable registry profiles, with a separate scale for each citation pair."""

from functools import lru_cache
from pathlib import Path
import html
import re
from matplotlib import get_data_path
from PIL import Image, ImageDraw, ImageFont, PngImagePlugin
from ento_audit.minor import census, fingerprint
from ento_audit.analysis import ROUTES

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


def draw(key, r, destination):
    im = Image.new("RGB", (720 * S, 139 * S), "white")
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
    metadata = PngImagePlugin.PngInfo()
    metadata.add_text("ContextSHA256", fingerprint(r))
    metadata.add_text("Title", title)
    im.save(destination, pnginfo=metadata, dpi=(300, 300))


def render():
    for key, row in census()["contexts"].items():
        draw(key, row, FIGURES / f"minor-{key.lower()}.png")


if __name__ == "__main__":
    render()
