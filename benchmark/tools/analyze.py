"""Scores one device benchmark run and writes benchmark/results/api<NN>/.

Usage: python3 analyze.py <device dir> <output dir>

<device dir> is the files/benchmark folder pulled from the emulator (encodes.csv, decisions.csv,
meta.json, encoded/). Rules: docs/auto-format.md, section 3. Policy numbers: policy.json.
"""

import csv
import json
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import PIL
from PIL import Image, features
from skimage.metrics import peak_signal_noise_ratio, structural_similarity
from ssimulacra2 import compute_ssimulacra2

TOOLS = Path(__file__).resolve().parent
CORPUS = Path(os.environ.get("CORPUS_DIR", TOOLS.parent / "corpus"))
LOSSY = ("webp_lossy", "jpeg")
CLASSES = ("static", "photo", "mixed")


def rgb(path):
    return np.asarray(Image.open(path).convert("RGB"))


def score(job):
    image, path = job
    reference = rgb(CORPUS / f"{image}.webp")
    test = rgb(path)
    ssim = structural_similarity(reference, test, channel_axis=2, gaussian_weights=True, sigma=1.5,
                                 use_sample_covariance=False, data_range=255)
    psnr = peak_signal_noise_ratio(reference, test, data_range=255)
    s2 = compute_ssimulacra2(str(CORPUS / f"{image}.webp"), str(path))
    return float(ssim), float(min(psnr, 99.0)), float(s2)


def read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows, fields):
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") for k in fields})


def fmt(value, digits=4):
    return f"{value:.{digits}f}" if isinstance(value, float) else str(value)


def kib(n):
    return f"{n / 1024:.0f}"


class Image_:
    def __init__(self, name, group, encodes):
        self.name = name
        self.group = group
        self.encodes = {(e["format"], int(e["quality"])): e for e in encodes}

    def get(self, fmt_, quality):
        return self.encodes[(fmt_, quality)]

    def allowed(self, e, policy):
        return float(e["ms_median"]) <= policy["time_budget_ms"]

    def lossless_winner(self, effort, policy):
        png = self.get("png", 100)
        webp = self.get("webp_lossless", effort)
        candidates = [c for c in (png, webp) if self.allowed(c, policy)] or [png, webp]
        if len(candidates) == 2:
            return png if int(png["bytes"]) <= int(webp["bytes"]) * (1 + policy["png_margin"]) else webp
        return candidates[0]

    def passes(self, e, policy):
        return e[policy["gate_metric"]] >= policy["gate_min"] and self.allowed(e, policy)

    def decide(self, lossy, effort, policy):
        lossless = self.lossless_winner(effort, policy)
        if lossy is not None and self.passes(lossy, policy) and int(lossless["bytes"]) / int(lossy["bytes"]) >= policy["lossy_ratio"]:
            return lossy
        return lossless

    def smallest_passing(self, fmt_, policy):
        passing = [e for (f, _), e in self.encodes.items() if f == fmt_ and self.passes(e, policy)]
        return min(passing, key=lambda e: int(e["bytes"])) if passing else None


def label(e):
    return {"png": "PNG", "webp_lossless": "WEBP_LOSSLESS", "webp_lossy": "WEBP_LOSSY", "jpeg": "JPEG"}[e["format"]]


def git_sha():
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=TOOLS, text=True).strip()
    except Exception:
        return os.environ.get("GITHUB_SHA", "unknown")


def main():
    device = Path(sys.argv[1])
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    policy = json.loads((TOOLS / "policy.json").read_text())
    meta = json.loads((device / "meta.json").read_text())
    q = meta["encodings"]["WEBP_LOSSY"]
    effort = meta["encodings"]["WEBP_LOSSLESS"]
    classifier = meta["classifier"]

    encodes = read_csv(device / "encodes.csv")
    jobs = []
    for e in encodes:
        if e["format"] in LOSSY:
            ext = "jpg" if e["format"] == "jpeg" else "webp"
            path = device / "encoded" / f"{e['image'].replace('/', '__')}__{e['format']}_{e['quality']}.{ext}"
            jobs.append((e, (e["image"], path)))
        else:
            e["ssim"], e["psnr"], e["ssimulacra2"] = 1.0, 99.0, 100.0
    with ProcessPoolExecutor() as pool:
        for (e, _), (ssim, psnr, s2) in zip(jobs, pool.map(score, [j for _, j in jobs], chunksize=4)):
            e["ssim"], e["psnr"], e["ssimulacra2"] = ssim, psnr, s2

    images = {}
    for e in encodes:
        images.setdefault(e["image"], []).append(e)
    images = {name: Image_(name, rows[0]["class"], rows) for name, rows in images.items()}
    calibrate_lossy_ratio(images, q, effort, policy)

    decisions = read_csv(device / "decisions.csv")
    for d in decisions:
        im = images[d["image"]]
        oracle = im.decide(im.get("webp_lossy", q), effort, policy)
        chosen = {"PNG": im.get("png", 100), "WEBP_LOSSLESS": im.get("webp_lossless", effort),
                  "WEBP_LOSSY": im.get("webp_lossy", q)}[d["choice"]]
        best_webp = im.smallest_passing("webp_lossy", policy)
        best_jpeg = im.smallest_passing("jpeg", policy)
        shadow_lossy = min([e for e in (best_webp, best_jpeg) if e], key=lambda e: int(e["bytes"]), default=None)
        shadow = im.decide(shadow_lossy, effort, policy)
        d.update({
            "oracle": label(oracle),
            "oracle_bytes": oracle["bytes"],
            "chosen_bytes": chosen["bytes"],
            "regret": int(chosen["bytes"]) / int(oracle["bytes"]) - 1,
            "gate_violation": d["choice"] == "WEBP_LOSSY" and not im.passes(chosen, policy),
            "png_bytes": im.get("png", 100)["bytes"],
            "webp_lossless_bytes": im.get("webp_lossless", effort)["bytes"],
            "webp_lossy_bytes": im.get("webp_lossy", q)["bytes"],
            "webp_lossy_ssim": im.get("webp_lossy", q)["ssim"],
            "webp_lossy_ssimulacra2": im.get("webp_lossy", q)["ssimulacra2"],
            "best_webp_lossy": f"q{best_webp['quality']} {best_webp['bytes']}" if best_webp else "none",
            "best_jpeg": f"q{best_jpeg['quality']} {best_jpeg['bytes']}" if best_jpeg else "none",
            "shadow_winner": f"{label(shadow)} q{shadow['quality']}",
            "jpeg_would_win": shadow["format"] == "jpeg",
        })

    encode_fields = ["image", "class", "width", "height", "format", "quality", "bytes", "ms_median", "ms_min", "ssim", "psnr", "ssimulacra2"]
    write_csv(out / "encodes.csv", [{**e, "ssim": fmt(e["ssim"], 5), "psnr": fmt(e["psnr"], 2), "ssimulacra2": fmt(e["ssimulacra2"], 2)}
                                    for e in encodes], encode_fields)
    decision_fields = ["image", "class", "width", "height", "flat", "photo_area", "colors", "classify_ms_median", "choice", "oracle",
                       "chosen_bytes", "oracle_bytes", "regret", "gate_violation", "png_bytes", "webp_lossless_bytes", "webp_lossy_bytes",
                       "webp_lossy_ssim", "webp_lossy_ssimulacra2", "best_webp_lossy", "best_jpeg", "shadow_winner", "jpeg_would_win"]
    write_csv(out / "decisions.csv", [{**d, "regret": fmt(d["regret"]), "webp_lossy_ssim": fmt(d["webp_lossy_ssim"], 5),
                                      "webp_lossy_ssimulacra2": fmt(d["webp_lossy_ssimulacra2"], 2)} for d in decisions],
              decision_fields)

    fit = fit_lossy_area(decisions, images, q, effort, policy, classifier["png_area_max"])
    run_meta = {
        "device": meta,
        "policy": policy,
        "commit": git_sha(),
        "analyzed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "tools": {"pillow": PIL.__version__, "libwebp_decoder": features.version("webp"), "numpy": np.__version__},
    }
    (out / "meta.json").write_text(json.dumps(run_meta, indent=2) + "\n")
    (out / "summary.md").write_text(summary(run_meta, decisions, images, q, effort, policy, classifier, fit))


def calibrate_lossy_ratio(images, q, effort, policy):
    """Sets the lossy ratio between UI and photo screenshots for the app's quality, unless policy.json fixes it."""
    if policy.get("lossy_ratio") != "auto":
        policy["lossy_ratio_note"] = "fixed in policy.json"
        return
    ratio = {name: int(im.lossless_winner(effort, policy)["bytes"]) / int(im.get("webp_lossy", q)["bytes"]) for name, im in images.items()}
    ui = max(r for name, r in ratio.items() if images[name].group == "static")
    photo = min(r for name, r in ratio.items() if images[name].group == "photo")
    policy["lossy_ratio"] = (ui * photo) ** 0.5
    gap = "gap" if ui < photo else "OVERLAP, UI and photo ratios overlap"
    policy["lossy_ratio_note"] = f"auto: geometric middle of UI max {ui:.2f}x and photo min {photo:.2f}x at q{q}, {gap}"


def fit_lossy_area(decisions, images, q, effort, policy, png_area_max):
    results = []
    for threshold in [i / 100 for i in range(1, 101)]:
        misses, violations, regret = 0, 0, 0.0
        for d in decisions:
            im = images[d["image"]]
            area = float(d["photo_area"])
            if area >= threshold:
                choice, chosen = "WEBP_LOSSY", im.get("webp_lossy", q)
            elif area <= png_area_max:
                choice, chosen = "PNG", im.get("png", 100)
            else:
                choice, chosen = "WEBP_LOSSLESS", im.get("webp_lossless", effort)
            misses += choice != d["oracle"]
            violations += choice == "WEBP_LOSSY" and not im.passes(chosen, policy)
            regret += abs(int(chosen["bytes"]) / int(d["oracle_bytes"]) - 1)
        results.append((misses + 2 * violations, threshold, misses, violations, regret / len(decisions)))
    score = min(r[0] for r in results)
    best = [r for r in results if r[0] == score]
    return {"low": best[0][1], "high": best[-1][1], "misses": best[0][2], "violations": best[0][3]}


def summary(run_meta, decisions, images, q, effort, policy, classifier, fit):
    device = run_meta["device"]
    lines = [f"# Format benchmark, API {device['api_level']} (Android {device['release']})", "",
             f"Analyzed {run_meta['analyzed_at']} at commit `{run_meta['commit'][:12]}`. Device: `{device['fingerprint']}`.",
             f"App settings: WebP lossy quality **{q}**, WebP lossless effort **{effort}**. "
             f"Policy: {policy['gate_metric']} >= {policy['gate_min']}, PNG margin {policy['png_margin']:.0%}, lossy ratio {policy['lossy_ratio']:.2f}x ({policy['lossy_ratio_note']}), "
             f"time budget {policy['time_budget_ms']} ms. Rules: `docs/auto-format.md`.", ""]

    n = len(decisions)
    agree = sum(d["choice"] == d["oracle"] for d in decisions)
    regrets = [d["regret"] for d in decisions]
    violations = sum(bool(d["gate_violation"]) for d in decisions)
    times = sorted(float(d["classify_ms_median"]) for d in decisions)
    lines += ["## Classifier", "",
              f"- **Agreement with oracle: {agree}/{n}**",
              f"- **Size regret** (chosen / oracle - 1; negative means smaller than the oracle but against the policy): mean {np.mean(regrets):.1%}, worst {max(regrets):.1%}",
              f"- **Gate violations:** {violations}",
              f"- **Classifier time:** median {np.median(times):.2f} ms, max {times[-1]:.2f} ms (emulator)",
              f"- **Best `LOSSY_AREA` range on this corpus:** {fit['low']:.2f} to {fit['high']:.2f} ({fit['misses']} disagreements, "
              f"{fit['violations']} gate violations); current {classifier['lossy_area']:.2f}", ""]

    lines += ["| Class | Images | Oracle PNG | Oracle WebP lossless | Oracle WebP lossy | Classifier agrees | JPEG would win |",
              "|---|--:|--:|--:|--:|--:|--:|"]
    for c in CLASSES:
        ds = [d for d in decisions if d["class"] == c]
        count = lambda o: sum(d["oracle"] == o for d in ds)
        lines.append(f"| {c} | {len(ds)} | {count('PNG')} | {count('WEBP_LOSSLESS')} | {count('WEBP_LOSSY')} | "
                     f"{sum(d['choice'] == d['oracle'] for d in ds)} | {sum(bool(d['jpeg_would_win']) for d in ds)} |")
    lines.append("")

    lines += ["## Per image", "", "Sizes in KiB. `best` columns: smallest setting of the grid that passes the quality gate.", "",
              "| Image | photo_area | flat | Auto | Oracle | PNG | WebP LL | WebP q" + str(q) + " (SSIMULACRA2, SSIM) | best WebP lossy | best JPEG | regret |",
              "|---|--:|--:|---|---|--:|--:|--:|---|---|--:|"]
    for d in sorted(decisions, key=lambda d: (CLASSES.index(d["class"]), d["image"])):
        best = lambda s: "none" if s == "none" else f"{s.split()[0]} {kib(int(s.split()[1]))}"
        lines.append(f"| {d['image']} | {float(d['photo_area']):.2f} | {float(d['flat']):.2f} | {d['choice']} | {d['oracle']} | "
                     f"{kib(int(d['png_bytes']))} | {kib(int(d['webp_lossless_bytes']))} | {kib(int(d['webp_lossy_bytes']))} ({d['webp_lossy_ssimulacra2']:.1f}, {d['webp_lossy_ssim']:.4f}) | "
                     f"{best(d['best_webp_lossy'])} | {best(d['best_jpeg'])} | {d['regret']:.1%} |")
    lines.append("")

    lines += ["## WebP lossy quality sweep", "", "Share of images passing the quality gate, and median size relative to the lossless winner.", "",
              "| Quality | " + " | ".join(f"{c} pass | {c} size" for c in CLASSES) + " |", "|--:|" + "--:|--:|" * len(CLASSES)]
    qualities = sorted({k[1] for im in images.values() for k in im.encodes if k[0] == "webp_lossy"})
    for quality in qualities:
        cells = []
        for c in CLASSES:
            ims = [im for im in images.values() if im.group == c]
            passing = sum(im.passes(im.get("webp_lossy", quality), policy) for im in ims)
            ratio = np.median([int(im.get("webp_lossy", quality)["bytes"]) / int(im.lossless_winner(effort, policy)["bytes"]) for im in ims])
            cells.append(f"{passing}/{len(ims)} | {ratio:.2f}")
        lines.append(f"| {quality} | " + " | ".join(cells) + " |")
    lines.append("")

    lines += ["## Lossless: PNG vs WebP lossless effort", "", "Median size relative to PNG and median encode time (ms).", "",
              "| Setting | " + " | ".join(f"{c} size | {c} ms" for c in CLASSES) + " |", "|---|" + "--:|--:|" * len(CLASSES)]
    efforts = sorted({k[1] for im in images.values() for k in im.encodes if k[0] == "webp_lossless"})
    for name, quality in [("png", 100)] + [("webp_lossless", e) for e in efforts]:
        cells = []
        for c in CLASSES:
            ims = [im for im in images.values() if im.group == c]
            ratio = np.median([int(im.get(name, quality)["bytes"]) / int(im.get("png", 100)["bytes"]) for im in ims])
            ms = np.median([float(im.get(name, quality)["ms_median"]) for im in ims])
            cells.append(f"{ratio:.2f} | {ms:.0f}")
        label_ = "PNG" if name == "png" else f"WebP lossless {quality}"
        lines.append(f"| {label_} | " + " | ".join(cells) + " |")
    lines.append("")

    lines += ["## JPEG shadow run", "",
              "JPEG against WebP lossy at equal quality (smallest passing setting of each), then the usual lossy-gain rule against lossless.", "",
              "| Image | Class | best WebP lossy | best JPEG | Shadow winner |", "|---|---|---|---|---|"]
    for d in sorted(decisions, key=lambda d: (CLASSES.index(d["class"]), d["image"])):
        if d["best_jpeg"] != "none" or d["best_webp_lossy"] != "none":
            best = lambda s: "none" if s == "none" else f"{s.split()[0]} {kib(int(s.split()[1]))} KiB"
            lines.append(f"| {d['image']} | {d['class']} | {best(d['best_webp_lossy'])} | {best(d['best_jpeg'])} | {d['shadow_winner']} |")
    wins = [d["image"] for d in decisions if d["jpeg_would_win"]]
    lines += ["", f"**JPEG would win on {len(wins)} of {n} images**" + (f": {', '.join(wins)}." if wins else "."), ""]
    return "\n".join(lines)


if __name__ == "__main__":
    main()
