"""Plots file size against SSIMULACRA2 and SSIM for every lossy setting of one benchmark run.

Usage: python3 plot_quality.py <results dir>

Reads <results dir>/encodes.csv (written by analyze.py) and writes quality.png and quality.md next to it.
Size is relative to the smallest lossless file the app can write for that image (PNG or WebP lossless).
"""

import csv
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

CLASSES = ("static", "photo", "mixed")
SERIES = {"webp_lossy": ("WebP lossy", "#2a6fdb"), "jpeg": ("JPEG", "#d9822b")}
TIERS = ((90, "90 visually lossless"), (85, "85 excellent"), (80, "80 very high"))


def load(results):
    rows = list(csv.DictReader(open(results / "encodes.csv", newline="")))
    images = {}
    for r in rows:
        images.setdefault(r["image"], {"class": r["class"], "encodes": {}})["encodes"][(r["format"], int(r["quality"]))] = r
    for im in images.values():
        lossless = [int(e["bytes"]) for (f, _), e in im["encodes"].items() if f == "png" or (f == "webp_lossless" and _ == 75)]
        im["lossless"] = min(lossless)
    return images


def points(images, cls, fmt_):
    qualities = sorted({q for im in images.values() for f, q in im["encodes"] if f == fmt_})
    out = {}
    for q in qualities:
        ims = [im for im in images.values() if im["class"] == cls and (fmt_, q) in im["encodes"]]
        out[q] = [(int(im["encodes"][(fmt_, q)]["bytes"]) / im["lossless"], float(im["encodes"][(fmt_, q)]["ssimulacra2"]),
                   float(im["encodes"][(fmt_, q)]["ssim"])) for im in ims]
    return out


def plot(images, results, title):
    fig, axes = plt.subplots(2, 3, figsize=(15, 9), sharex=True)
    for col, cls in enumerate(CLASSES):
        for row, (metric, idx) in enumerate((("SSIMULACRA2", 1), ("SSIM", 2))):
            ax = axes[row][col]
            for fmt_, (name, color) in SERIES.items():
                pts = points(images, cls, fmt_)
                for i in range(len(next(iter(pts.values())))):
                    ax.plot([pts[q][i][0] for q in pts], [pts[q][i][idx] for q in pts], color=color, alpha=0.12, lw=0.8)
                xs = [np.median([p[0] for p in pts[q]]) for q in pts]
                ys = [np.median([p[idx] for p in pts[q]]) for q in pts]
                ax.plot(xs, ys, "o-", color=color, lw=2, label=f"{name} median")
                for q, x, y in zip(pts, xs, ys):
                    if q in (70, 90, 100):
                        ax.annotate(f"q{q}", (x, y), textcoords="offset points", xytext=(4, -10), fontsize=8, color=color)
            if metric == "SSIMULACRA2":
                for level, text in TIERS:
                    ax.axhline(level, color="#888", lw=0.8, ls="--")
                    ax.text(0.032, level + 0.3, text, fontsize=7, color="#555")
                ax.set_ylim(60, 101)
            else:
                ax.set_ylim(0.9, 1.001)
            ax.axvline(1, color="#2e8b57", lw=1)
            ax.text(1.02, ax.get_ylim()[0] + 0.02 * (ax.get_ylim()[1] - ax.get_ylim()[0]), "lossless", color="#2e8b57", fontsize=8)
            ax.set_xscale("log")
            ax.set_xlim(0.03, 2)
            ax.grid(alpha=0.25, which="both")
            if row == 0:
                ax.set_title(f"{cls} ({sum(im['class'] == cls for im in images.values())} images)")
            if col == 0:
                ax.set_ylabel(metric)
            if row == 1:
                ax.set_xlabel("size relative to smallest lossless (log)")
    axes[0][0].legend(loc="upper left", fontsize=8)
    fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(results / "quality.png", dpi=110)
    plt.close(fig)


def table(images, title):
    lines = [f"# {title}", "",
             "Lossy settings against the quality tiers of SSIMULACRA2. Cells: images at or above the tier, "
             "and median size relative to the smallest lossless file (PNG or WebP lossless). Plot: `quality.png`.", "",
             "| Setting | Class | median SSIMULACRA2 | worst | >= 90 | >= 85 | >= 80 | median size |", "|---|---|--:|--:|--:|--:|--:|--:|"]
    for fmt_, (name, _) in SERIES.items():
        for cls in CLASSES:
            for q, pts in points(images, cls, fmt_).items():
                s2 = [p[1] for p in pts]
                n = len(pts)
                lines.append(f"| {name} q{q} | {cls} | {np.median(s2):.1f} | {min(s2):.1f} | {sum(s >= 90 for s in s2)}/{n} | "
                             f"{sum(s >= 85 for s in s2)}/{n} | {sum(s >= 80 for s in s2)}/{n} | {np.median([p[0] for p in pts]):.2f} |")
    return "\n".join(lines) + "\n"


def main(results):
    results = Path(results)
    images = load(results)
    title = f"Size vs quality, {results.name}, Android encoders"
    plot(images, results, title)
    (results / "quality.md").write_text(table(images, title))


if __name__ == "__main__":
    main(sys.argv[1])
