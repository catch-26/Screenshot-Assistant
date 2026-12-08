# Compression quality: measurements and decisions

Reference for choosing formats and quality levels. Rules for Auto itself: `docs/auto-format.md`. Raw data is not in the repository: every `Format benchmark` run uploads it as the artifact `format-benchmark-results` (`api<NN>/quality.md`, `overview.png`, `quality.png`, `encodes.csv`). The tables below are the record.

Numbers: API 36 emulator, 27 images (12 UI, 8 photo, 7 mixed), 1080x2400 and similar. API 34 writes byte-identical files. Size is relative to the smallest lossless file of the same image (PNG or WebP lossless), median per class.

## 1. Decisions

| Date | Decision | Why |
|---|---|---|
| 2026-12 | **WebP lossless at effort 0** for Auto and manual WEBP. **No bundled libwebp.** | Speed and battery first: effort 0 encodes in about half the time of effort 75 at the same size on photo screens; every bundled-libwebp setting that saves bytes is 2x to 3x slower (section 6). |
| 2026-12 | **Auto is lossless only:** PNG or WebP lossless (effort 75, later 0). | No Android lossy setting is visually lossless on every image (section 4). |
| 2026-12 | **Auto never picks JPEG.** | JPEG has no lossless mode in `Bitmap.compress`; JPG stays a manual choice. |
| 2026-12 | **No quality setting for users.** A later lossy mode is one on/off choice whose settings come from this benchmark. | Users cannot judge quality numbers; the benchmark can. |
| 2026-12 | Save message and chip show the format only (`WEBP`, not `WEBP lossless`). | Shorter toast; Auto never writes lossy. |
| earlier | Lossy WebP q90, then q95, for photo-heavy screens. Withdrawn. | Visible-loss risk without a user choice; see section 4. |

## 2. Metrics

**SSIMULACRA2** (main metric; scale from its authors, Cloudinary):

| Score | Meaning |
|--:|---|
| 100 | mathematically lossless |
| 90 | visually lossless: not noticeable in a flicker test at 1:1 |
| 85 | excellent: not noticeable when compared in place at 1:1 |
| 80 | very high: not noticeable side by side at 1:1 |
| 70 | high: artifacts noticeable only with the original next to it |

Between 85 and 90, a difference of 2 to 3 points usually shows only when flipping between the two images at 100 % zoom. Each extra point costs more bytes than the one before (JPEG q95 to q100 on mixed screens: +1.8 points, 2x the size).

**SSIM** (reported, not used for decisions): rates lossy UI almost perfect (0.996 to 0.998 at q95 to q100) and punishes smoothed photo noise, so it does not separate visible from invisible loss on screenshots. **PSNR** is in `encodes.csv` only.

## 3. Overview: lossless against q95 and q100

| Class | Setting | SSIMULACRA2 | SSIM | size | KiB |
|---|---|--:|--:|--:|--:|
| UI | **PNG** | 100 | 1.000 | **1.00** | 216 |
| UI | WebP lossless | 100 | 1.000 | 1.65 | 415 |
| UI | JPEG q100 | 91.2 | 0.998 | 1.50 | 312 |
| UI | JPEG q95 | 90.0 | 0.996 | 1.03 | 216 |
| UI | WebP q100 | 90.3 | 0.998 | 0.63 | 121 |
| UI | WebP q95 | 88.8 | 0.997 | 0.53 | 103 |
| photo | PNG | 100 | 1.000 | 1.08 | 1797 |
| photo | **WebP lossless** | 100 | 1.000 | **1.00** | 1542 |
| photo | JPEG q100 | 92.9 | 0.996 | 0.56 | 913 |
| photo | JPEG q95 | 89.8 | 0.989 | 0.28 | 419 |
| photo | WebP q100 | 88.6 | 0.989 | 0.28 | 398 |
| photo | WebP q95 | 86.2 | 0.987 | 0.19 | 262 |
| mixed | PNG | 100 | 1.000 | 1.05 | 1583 |
| mixed | **WebP lossless** | 100 | 1.000 | **1.00** | 1455 |
| mixed | JPEG q100 | 89.5 | 0.994 | 0.62 | 965 |
| mixed | JPEG q95 | 87.7 | 0.986 | 0.31 | 470 |
| mixed | WebP q100 | 87.0 | 0.993 | 0.30 | 491 |
| mixed | WebP q95 | 85.3 | 0.991 | 0.21 | 381 |

## 4. Findings

**Lossless**
- **PNG wins on UI, WebP lossless on photos, by little.** WebP lossless is 1.65x PNG on UI (Android runs it at `method 0`), 5 to 8 % smaller than PNG on photo and mixed screens.
- **Lossless Auto saves about 6 % against always-PNG** on the corpus (UI 0 %, photo 8 %, mixed 5 %).
- **Encode time (Android, emulator, medians):** PNG UI 148 ms, photo 638 ms, mixed 387 ms. WebP lossless effort 0: 89, 120, 93 ms; effort 75: 106, 334, 207 ms. PNG is the slowest encoder on every class.
- **Effort 0 vs 75:** same size on photo and mixed screens (0.93 to 0.98 of PNG), 1.84 vs 1.65 of PNG on UI (where Auto writes PNG anyway). Over the corpus, Auto at effort 0 takes 29 % less total encode time than at effort 75 for 0.3 % more bytes; the `WEBP_AREA` fit is unchanged (0.36 to 0.41).
- **Always WebP effort 0** would be the fastest (about 4x faster than always-PNG in total) but UI files 1.84x PNG; not adopted, Auto keeps PNG for UI.
- **WebP lossless effort 100** would raise that to about 11 % (UI 6 %, photo 10 %, mixed 13 %) at roughly 2x encode time (median 190 ms, worst 1.3 s on the emulator against 0.4 s at effort 75). Not adopted yet.

**Lossy WebP** (VP8, always 4:2:0 chroma, `method 3`)
- **q100 is not lossless:** 10 to 13 SSIMULACRA2 points below lossless; only 9 of 27 images reach 90; worst 80.6 (`home-wallpaper`). The curve flattens near 88 to 90, so no WebP quality is visually lossless on every image.
- **Photos:** q100 keeps all 8 at 85 or more (q95: 7 of 8), at 0.28 (q95: 0.19) of lossless. Below q90 quality drops faster than size.
- **UI:** saves least (0.53 to 0.63 of PNG) and softens coloured text; 6 of 12 reach 90 at q100.
- **Text over photos** (`article`, `music`) suffers most from 4:2:0: 4 to 5 points below JPEG q100.

**JPEG**
- **JPEG q100 is not lossless either** (median 90.8). It beats WebP q100 on every image, by a median of 1.5 points; no WebP quality reaches JPEG q100's score on any image.
- **At equal size the two are close:** JPEG q95 vs WebP q100 on photos 89.8 vs 88.6 at 0.28; mixed 87.7 vs 87.0 at about 0.3. JPEG's lead at q100 is bought with 2x the bytes.
- **UI:** JPEG is larger than lossless PNG at q95 and above (1.03 and 1.50). Never use it for UI.
- **Shadow run** (smallest passing setting at SSIMULACRA2 >= 80): JPEG beats WebP lossy on 1 of 27 images, by 1 %.

## 5. Options for a later lossy mode

One user choice ("smaller files"), settings fixed by the benchmark. Ranked:

1. **Lossy only for photo-heavy screens, UI stays PNG.** WebP q100 on photo and mixed (0.28 to 0.30 of lossless, all >= 80, most >= 85). Keeps text pixel-exact, where lossy gains least.
2. **Same with JPEG q95.** Equal size, about 1 point better on photos, opens everywhere; no transparency, larger on UI.
3. **Lossy for everything.** Extra UI saving is small (about 0.6x of PNG) for visible text softening. Not recommended.

With a bundled libwebp (section 6), option 1 becomes WebP q100 with sharp YUV, and near-lossless 60 is a candidate for a "lossy but transparent" mode on every content type.

Before shipping any of these: check the chosen setting in a flicker test on a phone, and rerun the benchmark on the newest API level.

## 6. Bundled libwebp: closing the gap to JPEG q100

Android's `Bitmap.compress` exposes only quality, so WebP runs without sharp YUV, at lossless `method 0`, and without near-lossless. Desktop libwebp 1.3.2 (`cwebp`) reproduces Android exactly (`q100_m3` and `ll_m0`: same SSIMULACRA2, bytes within 0.6 %), so these rows show what bundling libwebp in the app would change. Script: `benchmark/tools/libwebp_variants.py`. Medians over all 27 images, size relative to today's smallest Android lossless file; time is one desktop core, Android's own settings for scale.

| Setting | SSIMULACRA2 | worst | >= 90 | size | ms |
|---|--:|--:|--:|--:|--:|
| Android WebP q100 (`q100_m3`) | 88.2 | 80.6 | 9 | 0.34 | 226 |
| Android JPEG q100 | 90.8 | 81.6 | 14 | 0.65 | |
| **WebP q100 + sharp YUV** (`q100_m3_sharp`) | **91.6** | **88.3** | 18 | **0.36** | 461 |
| WebP q100 + sharp YUV, method 6, sns 0, filter 0 or preset text | 91.5 | 88.0 | 19 | 0.36 to 0.38 | ~600 |
| WebP q95 + sharp YUV | 90.0 | 86.2 | 13 | 0.27 | ~550 |
| **Near-lossless 60** (`nl60_m2`) | **95.7** | **93.7** | **27** | **0.54** | 1767 |
| Near-lossless 60, method 1 | 95.7 | 93.8 | 27 | 0.60 | 1488 |
| Near-lossless 40 / 80, method 4 | 93.0 / 96.9 | 89.5 / 95.7 | 26 / 27 | 0.51 / 0.61 | |
| Android WebP lossless (`ll_m0`) | 100 | 100 | 27 | 1.04 | 223 |
| **WebP lossless, method 1** | 100 | 100 | 27 | **0.76** | 699 |
| WebP lossless, method 2 / 4 | 100 | 100 | 27 | 0.75 / 0.73 | 896 / ~1000 |

Per class, size relative to today's lossless: lossless method 2 is UI 0.49, photo 0.78, mixed 0.76 (so it beats PNG on UI by 2x); near-lossless 60 is UI 0.38, photo 0.58, mixed 0.57; sharp YUV q100 is UI 0.65, photo 0.29, mixed 0.32.

Findings:
- **Sharp YUV is the colour-conversion lever.** It fixes the RGB to YUV 4:2:0 conversion at edges: +3.4 points median, worst image 80.6 to 88.3, all 27 at 85 or more, for 5 % more bytes. It beats JPEG q100 on median and worst score at about half the size.
- **Method, spatial noise shaping, filter and the text preset change nothing** at q100.
- **Near-lossless** (lossless WebP that rounds pixel values near edges; no chroma subsampling, no blocks) is the closest to "lossless with some bits shifted": every image at 93.7 or more, half the size of today's lossless, but about 1.5x JPEG q100's size and the slowest option.
- **Plain lossless with a real method** is the cheapest win and keeps pixels exact: 25 % smaller than today's best lossless, and half of PNG on UI.
- **Cost of bundling:** libwebp with sharpyuv is about 0.5 MB per ABI (desktop x86_64 build: 494 KB + 23 KB); the APK is 2.2 MB today. Encode time grows 2x (sharp YUV) to 3x (lossless method 1) to 8x (near-lossless) against Android's settings; phone times are not measured yet.

## 7. Size against encode time (lossless)

Corpus totals for the 27 images, Android encoders on the API 36 emulator; libwebp method rows are desktop times scaled to the emulator through Android's effort 0 [estimate]. Relative to Auto with PNG for UI and WebP effort 75 for photo screens (before 2026-12-08).

| Strategy | total encode time | total size | time | size |
|---|--:|--:|--:|--:|
| Always WebP lossless effort 0 | 3.1 s | 33.6 MiB | 0.38 | 1.154 |
| **Auto: PNG + WebP effort 0 (chosen)** | **5.7 s** | **29.2 MiB** | **0.71** | **1.003** |
| Auto: PNG + WebP effort 75 | 8.0 s | 29.2 MiB | 1.00 | 1.000 |
| Auto: PNG + libwebp method 1 | 10.1 s | 25.7 MiB | 1.26 | 0.883 |
| Always PNG | 11.9 s | 31.0 MiB | 1.49 | 1.065 |
| Auto: libwebp method 1 everywhere | 15.8 s | 22.8 MiB | 1.97 | 0.783 |

Per class, median ms per image and size against PNG (UI / photo / mixed): PNG 148 / 638 / 387 ms. WebP effort 0: 89 / 120 / 93 ms at 1.84 / 0.93 / 0.98. Effort 75: 106 / 334 / 207 ms at 1.65 / 0.93 / 0.96. Effort 100: 119 / 662 / 396 ms at 1.19 / 0.91 / 0.89. libwebp method 1: about 350 / 570 / 620 ms at 0.57 / 0.75 / 0.77.

- **Knee:** Android WebP effort 0 on photo screens. Effort 25 to 75 add up to 2.8x time for 0 to 2 % smaller files; effort 100 and every bundled-libwebp method cost 2x to 5x the time.
- **PNG for UI is the largest remaining cost** (148 ms against 89 ms for WebP effort 0), kept because WebP effort 0 makes UI files 1.84x larger.
- Phone times are not measured; the emulator runs the same encoder code, so ratios should hold [Moderate].

## 8. Rerun and update

- **When:** new Android version (encoders ship with the system image), changes to the corpus, the classifier or the encoder settings. Workflow `Format benchmark`, run by hand; results come back as an artifact, nothing is committed.
- **Regenerate plots and tables locally:** `python3 benchmark/tools/plot_quality.py <artifact>/api36`.
- **Desktop libwebp variants:** `python3 benchmark/tools/libwebp_variants.py /tmp/webp /tmp/webp/results.csv` (needs `cwebp`/`dwebp`; about 25 minutes on one core).
- **Update this file** when a number in sections 3 and 4 moves by more than 1 point or 5 % size, and log decisions in section 1.
