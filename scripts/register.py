"""Check the proposed E946 quarter-turn using the archived Chen et al. PDF.

The orientation and approximate scale are hypotheses from the screening record.
Registration uses the left part of Fig. 5b only. The right part checks transfer
within this panel. These spatially correlated pixels are not independent trials.
"""

import argparse
import hashlib
import io
import json
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.optimize import minimize
from scipy.signal import fftconvolve

SHA256 = "f5bdce566d1e40628120c59a2035c285249ef525025203a278b8958e2bc31625"


def green_channel(pdf, page):
    (image,) = pdf[page - 1].get_images()
    data = pdf.extract_image(image[0])["image"]
    with Image.open(io.BytesIO(data)) as raster:
        return np.asarray(raster.getchannel("G"), dtype=float)


def correlate(a, b):
    return float(np.corrcoef(a.ravel(), b.ravel())[0, 1])


def register(path):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError("E946 PDF does not match the archived source")
    with pymupdf.open(stream=data, filetype="pdf") as pdf:
        source = green_channel(pdf, 4)
        target = green_channel(pdf, 6)

    # Zero-based pixels in embedded images. Exclude labels and margins.
    x, y = np.meshgrid(np.arange(80, 538, 3), np.arange(266, 540, 3))
    observed = target[y, x]
    train = x < 300
    # Locate the left crop at the dossier's approximate scale, then refine.
    patch = Image.fromarray(target[266:540, 80:300])
    template = np.asarray(patch.resize((177, 221), Image.Resampling.BICUBIC))
    response = fftconvolve(
        np.rot90(source, -1), (template - template.mean())[::-1, ::-1], mode="valid"
    )
    j, i = np.unravel_index(np.argmax(response), response.shape)

    def sample(params):
        row, column, scale = params
        coordinates = [row - (x - 80) / scale, column + (y - 266) / scale]
        return map_coordinates(source, coordinates, order=1)

    def loss(params):
        return -correlate(sample(params)[train], observed[train])

    start = [source.shape[0] - 1 - i, j, 1.24]
    fit = minimize(
        loss, start, method="Nelder-Mead", bounds=[(None, None)] * 2 + [(1, 2)]
    )
    if not fit.success:
        raise RuntimeError(fit.message)
    predicted = sample(fit.x)
    # Each strip covers both plant rows. Off-diagonal comparisons displace
    # the match by one or two plant columns without fitting another transform.
    matrix = [
        [round(correlate(a, b), 3) for b in np.hsplit(observed, 3)]
        for a in np.hsplit(predicted, 3)
    ]
    return {
        "pdf_sha256": SHA256,
        "clockwise_degrees_fixed": 90,
        "source_row_column_scale": fit.x.round(6).tolist(),
        "training_r": round(-fit.fun, 3),
        "held_out_r": round(correlate(predicted[~train], observed[~train]), 3),
        "strip_r": matrix,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    print(json.dumps(register(parser.parse_args().pdf), indent=2))
