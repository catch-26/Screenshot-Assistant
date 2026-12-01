# Auto image format: spec and plan

Status: in progress. Owner: the maintainer. This file is the single source for how Auto works, how it is benchmarked and how its thresholds are set.

## 1. Goal

A new image format choice, **Auto**, picks the format for each screenshot on the device:

- **Candidates:** PNG and WebP lossless. **Auto is a format selector, not a compression knob:** every format is written lossless or at maximum quality, and Auto only picks the smaller lossless file. Lossy WebP was tried (sections 3 and 10) and is off until the app can offer visually transparent lossy compression (`"auto_lossy": false` in `policy.json`). **JPEG is not chosen by Auto** for now; JPG stays a manual choice for compatibility. The benchmark still measures JPEG as a shadow candidate under the same rules (section 3), and if JPEG wins on file size at the same quality bar for some content class, that is reported and the maintainer decides whether Auto may pick it.
- **Cheap:** the decision reads a sparse sample of the pixels and costs a few milliseconds. It never trial-encodes.
- **Visible:** whenever Auto is selected, the editor shows the format Auto picked for the current image, and the save message names it.
- **Re-checkable:** the thresholds come from a benchmark on the Android encoder itself. The corpus, the benchmark code and every result are in this repository, so the benchmark can be rerun when the encoders change (new Android version).

## 2. What the Android encoders actually do

`Bitmap.compress(format, quality, stream)` is the only encoder the app uses. In AOSP (`frameworks/base/libs/hwui/hwui/Bitmap.cpp` and Skia `SkWebpEncoder`):

| Call | Encoder settings |
|---|---|
| `PNG` | Skia PNG encoder, default zlib settings, RGBA 8-bit, no palette reduction. `quality` is ignored. |
| `WEBP_LOSSLESS, q` | libwebp lossless, `quality = q` (compression effort), `method = 0`. |
| `WEBP_LOSSY, q` | libwebp lossy, `quality = q`, `method = 3`. |
| `WEBP, 100` (deprecated, used by the manual WEBP choice so far) | Same as `WEBP_LOSSLESS, 75`. |
| `WEBP, q < 100` (deprecated) | Same as `WEBP_LOSSY, q`. |
| `JPEG, q` | Skia JPEG encoder (libjpeg-turbo), quality `q`. |

Consequences:

- Desktop numbers (Pillow, `cwebp -m 6`) do not carry over: the method is fixed by Skia and cannot be set from the app. The benchmark therefore runs on an Android emulator with the real `Bitmap.compress`.
- The encoders ship with the Android system image, not with the app. "Encoder update" means a new Android version, so the benchmark runs per API level.

## 3. Which format is "best" (benchmark ground truth)

For each benchmark image the oracle picks the best Auto candidate from the measured sizes, encode times and quality scores:

1. **Lossless pair.** Take the smaller of PNG and WebP lossless, except that **PNG wins while it is at most `PNG_MARGIN` (10 %) larger** than WebP lossless. PNG opens everywhere, so a small size penalty is worth it.
2. **Lossy gate.** WebP lossy at the app's Auto quality `Q` is allowed only if its **SSIMULACRA2 score is at least `GATE_MIN` (80)** against the original pixels. SSIMULACRA2 (Cloudinary/JPEG XL project) is built to rate compression artifacts the same way across content; 90 is about visually lossless at 1:1, 80 is very high quality. SSIM and PSNR are reported too.
3. **Lossy must pay off by a lot.** WebP lossy wins only if the lossless winner from step 1 is at least `LOSSY_RATIO` times larger. The ratio depends on the quality `Q`, so it is not a fixed number: with `"lossy_ratio": "auto"` in `policy.json` the analysis puts it at the geometric middle between the largest ratio of any `static` image and the smallest ratio of any `photo` image, measured at the app's `Q` (about 4.5x at q90, about 3.5x at q95 on the first emulator runs). Screenshots stay pixel-exact unless lossless would be wasteful, and the rule re-calibrates itself when `Q` or the encoder changes. The report says if UI and photo ratios ever overlap.
4. **Time budget.** A candidate whose median encode time is over `TIME_BUDGET_MS` (1500 ms on the benchmark emulator) is not allowed.

Why not SSIM >= 0.985 and a 25 % gain (the first draft): a desktop dry run (Pillow encoders as a stand-in) showed both rules contradict the goal. Lossy WebP at quality 90 keeps SSIM above 0.995 on plain UI and is 2.5 to 4x smaller, so the oracle would pick lossy for every UI screenshot. At the same time SSIM punishes the smoothing of photo noise, so most photos failed 0.985 at quality 90 and the oracle sent them to lossless files of 2 to 4 MB. SSIMULACRA2 also rates lossy UI highly, so no quality metric alone separates the two; the size ratio does: at q90, UI gains 2 to 4x from lossy, photo-heavy screens 5 to 13x.

5. **JPEG shadow run.** JPEG is compared with WebP lossy at equal quality, not at equal quality number: for each image, take the smallest JPEG and the smallest WebP lossy file from the benchmark grid that pass the quality gate. The smaller of the two then goes through steps 3 and 4 against the lossless winner. The report lists per image and per class where JPEG would win this way. It does not change the oracle used to judge the classifier.

These numbers live in `benchmark/tools/policy.json` and are written into every result, so a result always says which policy produced it. `Q` and the WebP lossless effort are app constants (section 5) that the device writes into its results.

## 4. Corpus

`benchmark/corpus/` holds phone-sized test images, stored as lossless WebP (exact pixels, about 30 % smaller than PNG). Every file is listed with source and license in `benchmark/corpus/SOURCES.md`. Classes, named by the folder:

| Class | Expected winner | Content |
|---|---|---|
| `static` | PNG or WebP lossless | UI, text, chat, settings, code, charts, desktop and phone screenshots |
| `photo` | WebP lossy | A photo filling most of the screen (gallery viewer, camera preview, wallpaper) |
| `mixed` | Depends on photo share | Feeds, articles with images, chats with pictures, image grids, maps |

The class is only a label for reporting. Ground truth is always the oracle from section 3, so a `mixed` image can rightly be PNG.

Sources: CC0 screenshots (GB82-SC), CC0 photos (GB82), Unsplash-License photos (CLIC 2025), the app's own store screenshots (Apache 2.0), and synthetic UI pages rendered by `benchmark/tools/build_corpus.py`. The corpus is built once in a cloud session and committed; the script documents every step so it can be rebuilt.

## 5. On-device classifier

Code: `app/src/main/java/.../image/AutoFormat.kt`, pure Kotlin over rows of ARGB pixels, unit-tested on the JVM.

**Sampling.** Every `ROW_STEP`-th row of the image is read in full with `Bitmap.getPixels` (one row buffer, no scaled copy). For a 1080x2400 screenshot and `ROW_STEP = 8` that is 300 rows, 324,000 pixels, about 12 % of the image.

**Features** (all on the sampled rows):

- `flat`: share of horizontal neighbour pairs with exactly the same colour. UI is mostly flat (> 0.8); photos almost never are (< 0.1).
- `photoArea`: the image is split into tiles of `TILE` x `TILE` pixels. A tile is photo-like if less than `TILE_FLAT_MAX` of its sampled neighbour pairs are equal and its sampled pixels use at least `TILE_COLORS_MIN` distinct colours. `photoArea` is the share of photo-like tiles.
- `colors`: distinct colours among the sampled pixels, counted up to a cap.

**Decision:** `photoArea >= WEBP_AREA` (0.38) gives WebP lossless at effort 75, anything else gives PNG. With lossy off, the oracle is the lossless pair of section 3, step 1. On the API 36 run, WebP lossless beats PNG by more than the 10 % margin only on photo-heavy screens (`photoArea` 0.41 and up, plus `article` at 0.20); photo viewers with black bars and all UI screenshots stay smaller as PNG. Any `WEBP_AREA` from 0.36 to 0.41 gives the same result: 22 of 27 agree with the oracle, and four of the five differences are screens where WebP lossless is 2 to 8 % smaller than PNG, inside the margin.

Before lossy was turned off, the decision was: `photoArea >= 0.10` gives WebP lossy at quality 90, later 95; `photoArea <= 0.05` gives PNG; anything in between WebP lossless.

`flat` and `colors` are measured and reported but not used yet. Starting values come from the desktop dry run: every UI screenshot had `photoArea` at most 0.02, every screen the oracle wanted lossy had at least 0.14, even a photo viewer with black bars (the photo dominates the file size long before it dominates the area). Skia's WebP lossless runs at `method = 0`, and in the dry run that made it larger than PNG on UI, hence PNG for plain UI. The first emulator run (API 34 and 36, `benchmark/results/`) confirmed these values: Auto matches the oracle on 24 of 27 images, every UI screenshot gets PNG, every photo screen gets WebP lossy, and any `LOSSY_AREA` from 0.02 to 0.13 gives the same result. The three differences: `wiki-crop` (PNG where WebP lossless is 33 % smaller, on a 123 KiB file), `article` (lossy where lossy is only 3.8x smaller, under the ratio rule) and `home-wallpaper` (lossy at SSIMULACRA2 77.8, just under the gate of 80; the next passing WebP setting is quality 100). Sizes and quality were the same on both API levels; the classifier took about 4 ms per 1080x2400 image on the emulator.

**When it runs:** when the editor opens (on the full screenshot, to show the expected format right away) and again on the final cropped and edited image when saving or sharing. If the second decision differs, the format chip updates before the file is written.

**Budget:** under 10 ms for a 1080x2400 image on the benchmark emulator; the benchmark measures and reports it.

## 6. UI

- **Start screen:** the format buttons become Auto, JPG, PNG, WEBP. Auto is the default when no format was chosen before; a stored choice is kept.
- **Editor:** with Auto, the format chip shows `AUTO · PNG`, `AUTO · WEBP` and so on for the current image. The drawer lists Auto first. Picking a fixed format in the drawer applies to this screenshot only, as today.
- **Save message:** names the written format only, for example `Saved as WEBP to Pictures/Screenshots`, with no "lossless" or "lossy" suffix.
- **Manual WEBP** keeps writing lossless WebP exactly as before (now spelled `WEBP_LOSSLESS, 75`, which produces identical files).

## 7. Benchmark pipeline (what runs where)

| Step | Where | Why there |
|---|---|---|
| Build the corpus (download, compose, render synthetic UIs) | Cloud session, once; output committed | Needs a browser and network; output must be fixed so runs stay comparable |
| Encode every image with every candidate, measure size and time, run the classifier | GitHub Actions, Android emulator (`format-benchmark.yml`), one job per API level | Must be the real `Bitmap.compress` of that Android version; no local Android tooling needed |
| Score quality (SSIMULACRA2, SSIM, PSNR), apply the oracle, compare with the classifier, fit suggested thresholds | Same workflow, Python (`benchmark/tools/analyze.py`) | Desktop decoding of WebP is exact and the maths is easier in numpy |
| Commit results | Same workflow, to the branch it ran on | Results are reviewed and merged with the change that caused them |
| Classify on the device | App | The only part that ships |

**Instrumented benchmark:** `app/src/androidTest/.../FormatBenchmarkTest.kt`. It is skipped unless the runner argument `benchmark=true` is set, so normal instrumented runs are unaffected. Encoder grid: PNG; WebP lossless effort 0, 25, 50, 75, 100; WebP lossy quality 70, 75, 80, 85, 90, 95, 100; JPEG 70, 75, 80, 85, 90, 95, 98, 100 (shadow candidate, never picked by the app). Each encode runs 3 times after one warm-up; the median time is kept. Lossy outputs are pulled from the emulator for scoring.

**Results:** `benchmark/results/api<NN>/` with `encodes.csv` (one row per image and setting), `decisions.csv` (one row per image: features, classifier choice, oracle choice, size regret), `summary.md` (tables), `quality.md` and `quality.png` (size against SSIMULACRA2 and SSIM for every lossy setting, `benchmark/tools/plot_quality.py`), and `meta.json` (API level, device fingerprint, app constants, policy, commit, date).

**Quality of the classifier** is reported as:

- agreement with the oracle, per class;
- size regret: chosen size / oracle size - 1, mean and worst case;
- gate violations: images where Auto chose lossy but the quality gate fails (must be 0).

**When to rerun:** on a pull request that touches the corpus, the classifier, the encoder settings or the benchmark code (automatic), after raising `targetSdk` or `compileSdk`, and by hand from the Actions tab (`Format benchmark` > Run workflow) with a list of API levels.

## 8. Plan

1. Spec (this file).
2. Corpus: build, store, document sources.
3. Benchmark: instrumented test, analysis script, workflow that commits results.
4. App: `AutoFormat` classifier with unit tests, Auto in start screen and editor, chip and save message show the picked format.
5. First emulator run; set `Q`, `LOSSLESS_EFFORT` and classifier thresholds from it; rerun to confirm.
6. Pre-release for testing on a real phone.

## 9. Open points

- **PNG may rarely win on size.** WebP lossless is usually 20 to 40 % smaller than Android's PNG on screenshots. If the benchmark confirms that, Auto picks PNG only through the `PNG_MARGIN` compatibility rule, and that margin is the knob to decide on.
- **JPEG in Auto:** decided by the maintainer after the first benchmark, based on the JPEG shadow run.
- **Lossy in Auto:** off until there is a transparent setting (section 10) and, probably, a user-facing quality control.
- **Emulator timings are not phone timings.** Sizes and quality are exact (same encoder code); encode and classifier times are only comparable within one run.

## 10. Lossy WebP and visual transparency

The target for any later lossy mode is **visually transparent**: no artifacts a person can see, measured as SSIMULACRA2 >= 90 ("visually lossless, not noticeable in a flicker test at 1:1" in the metric's own scale; 85 is "excellent", 80 "very high, not noticeable side by side"). Plot and table per API level: `benchmark/results/api<NN>/quality.png` and `quality.md`. Numbers below are from API 36; API 34 writes identical files.

- **WebP q100 lossy is not lossless.** It is still VP8 with 4:2:0 chroma, so colour edges and text are softened. Median SSIMULACRA2 is 90.3 on UI, 88.6 on photos, 87.0 on mixed screens; worst 80.6 (`home-wallpaper`). Only 9 of 27 images reach 90; all reach 80 and 25 of 27 reach 85.
- **Size:** q100 is 0.63 (UI), 0.28 (photo) and 0.30 (mixed) of the smallest lossless file, median. Compared with WebP lossless itself (effort 75) it is 0.12 to 0.71, median about 0.27.
- **No Android WebP lossy setting is transparent on every image.** The curve flattens near 88 to 90 and stops at q100. JPEG at q95 to q100 reaches higher scores on photos (median 89.8 and 92.9) but at 0.28 and 0.56 of lossless, and is larger than lossless on UI.
- **Sweet spots on this corpus:** for photos, WebP q95 to q100 keeps every image at 85 or more at about 0.2 to 0.3 of lossless; below q90 the score drops faster than the size. For UI, lossy saves less (0.4 to 0.6 of PNG at q90 to q100) and never reaches 90 on most images, so UI should stay lossless.

