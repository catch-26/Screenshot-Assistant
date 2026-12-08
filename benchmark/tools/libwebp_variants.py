"""Encodes the corpus with desktop libwebp (cwebp) settings that Android's Bitmap.compress cannot use, and scores them.

Usage: python3 libwebp_variants.py <work dir> <results csv>

Needs cwebp and dwebp on PATH. q100_m3 and ll_m0 reproduce Android's WEBP_LOSSY 100 and WEBP_LOSSLESS 75 byte for byte
(within 0.6 %), so the other rows show what a bundled libwebp would change. Encodes run one at a time so times are comparable.
Findings: docs/compression-quality.md, section 6.
"""

import csv
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image
from ssimulacra2 import compute_ssimulacra2

CORPUS = Path(__file__).resolve().parent.parent / "corpus"
VARIANTS = {
    "q100_m3": "-q 100 -m 3",
    "q100_m3_sharp": "-q 100 -m 3 -sharp_yuv",
    "q100_m6": "-q 100 -m 6",
    "q100_m6_sharp": "-q 100 -m 6 -sharp_yuv",
    "q100_m6_sharp_sns0_f0": "-q 100 -m 6 -sharp_yuv -sns 0 -f 0",
    "q100_m6_sharp_text": "-preset text -q 100 -m 6 -sharp_yuv",
    "q95_m6_sharp": "-q 95 -m 6 -sharp_yuv",
    "ll_m0": "-lossless -q 75 -m 0",
    "ll_m1": "-lossless -q 25 -m 1",
    "ll_m2": "-lossless -q 50 -m 2",
    "ll_m4": "-lossless -q 75 -m 4",
    "nl60_m1": "-lossless -near_lossless 60 -q 25 -m 1",
    "nl60_m2": "-lossless -near_lossless 60 -q 50 -m 2",
    "nl40_m4": "-lossless -near_lossless 40 -q 75 -m 4",
    "nl60_m4": "-lossless -near_lossless 60 -q 75 -m 4",
    "nl80_m4": "-lossless -near_lossless 80 -q 75 -m 4",
}


def encode(args):
    work, image, variant = args
    stem = image.replace("/", "__")
    source = work / f"{stem}.png"
    out = work / f"{stem}__{variant}.webp"
    decoded = work / f"{stem}__{variant}.png"
    start = time.perf_counter()
    subprocess.run(["cwebp", "-quiet", *VARIANTS[variant].split(), str(source), "-o", str(out)], check=True)
    ms = (time.perf_counter() - start) * 1000
    subprocess.run(["dwebp", "-quiet", str(out), "-o", str(decoded)], check=True)
    score = compute_ssimulacra2(str(source), str(decoded))
    decoded.unlink()
    return {"image": image, "class": image.split("/")[0], "variant": variant, "bytes": out.stat().st_size, "ms": round(ms),
            "ssimulacra2": round(score, 2)}


def main(work, results):
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True)
    images = [str(p.relative_to(CORPUS).with_suffix("")) for p in sorted(CORPUS.glob("*/*.webp"))]
    for image in images:
        Image.open(CORPUS / f"{image}.webp").convert("RGB").save(work / f"{image.replace('/', '__')}.png")
    with ProcessPoolExecutor(1) as pool:
        rows = list(pool.map(encode, [(work, i, v) for i in images for v in VARIANTS]))
    with open(results, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
