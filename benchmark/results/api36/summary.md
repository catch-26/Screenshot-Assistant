# Format benchmark, API 36 (Android 16)

Analyzed 2026-12-01T11:12:47+00:00 at commit `d97da7be6cce`. Device: `google/sdk_gphone64_x86_64/emu64xa:16/BE2A.250530.026.F3/13894323:userdebug/dev-keys`.
App settings: Auto picks PNG or WebP lossless effort **75**, lossy off; WebP lossy reference quality **100** (columns and shadow run only). Policy: ssimulacra2 >= 80, PNG margin 10%, lossy ratio 2.79x (auto: geometric middle of UI max 2.61x and photo min 2.98x at q100, gap), time budget 1500 ms. Rules: `docs/auto-format.md`.

## Classifier

- **Agreement with oracle: 22/27**
- **Size regret** (chosen / oracle - 1; negative means smaller than the oracle but against the policy): mean 1.9%, worst 47.4%
- **Gate violations:** 0
- **Classifier time:** median 4.77 ms, max 9.09 ms (emulator)
- **Best `WEBP_AREA` range on this corpus:** 0.36 to 0.41 (5 disagreements); current 0.38
- **Size vs quality of every lossy setting:** `quality.md`, `quality.png`

| Class | Images | Oracle PNG | Oracle WebP lossless | Oracle WebP lossy | Classifier agrees | JPEG would win |
|---|--:|--:|--:|--:|--:|--:|
| static | 12 | 11 | 1 | 0 | 11 | 0 |
| photo | 8 | 4 | 4 | 0 | 7 | 1 |
| mixed | 7 | 5 | 2 | 0 | 4 | 1 |

## Per image

Sizes in KiB. `best` columns: smallest setting of the grid that passes the quality gate.

| Image | photo_area | flat | Auto | Oracle | PNG | WebP LL | WebP q100 (SSIMULACRA2, SSIM) | best WebP lossy | best JPEG | regret |
|---|--:|--:|---|---|--:|--:|--:|---|---|--:|
| static/app-draw | 0.00 | 0.95 | PNG | PNG | 225 | 399 | 100 (90.0, 0.9966) | q70 36 | q70 92 | 0.0% |
| static/app-editor | 0.00 | 0.94 | PNG | PNG | 258 | 320 | 112 (90.6, 0.9991) | q70 48 | q75 130 | 0.0% |
| static/app-setup | 0.00 | 0.97 | PNG | PNG | 147 | 277 | 108 (88.0, 0.9952) | q70 50 | q80 131 | 0.0% |
| static/chart-light | 0.00 | 0.76 | PNG | PNG | 122 | 420 | 56 (90.7, 0.9962) | q70 23 | q75 70 | 0.0% |
| static/chat-dark | 0.00 | 0.97 | PNG | PNG | 193 | 296 | 136 (86.2, 0.9976) | q80 67 | q85 155 | 0.0% |
| static/code-dark | 0.00 | 0.97 | PNG | PNG | 172 | 575 | 116 (92.2, 0.9983) | q70 47 | q80 107 | 0.0% |
| static/desktop-dark-crop | 0.02 | 0.89 | PNG | PNG | 427 | 423 | 300 (88.2, 0.9990) | q75 146 | q90 349 | 0.0% |
| static/gmessages | 0.00 | 0.96 | PNG | PNG | 349 | 1040 | 134 (92.1, 0.9989) | q70 58 | q70 137 | 0.0% |
| static/imessage | 0.02 | 0.88 | PNG | PNG | 433 | 640 | 174 (83.5, 0.9890) | q80 82 | q90 220 | 0.0% |
| static/inbox-light | 0.00 | 0.96 | PNG | PNG | 278 | 411 | 182 (93.1, 0.9994) | q70 81 | q75 164 | 0.0% |
| static/settings-light | 0.00 | 0.97 | PNG | PNG | 206 | 492 | 126 (93.2, 0.9996) | q70 57 | q70 111 | 0.0% |
| static/wiki-crop | 0.02 | 0.96 | PNG | WEBP_LOSSLESS | 123 | 83 | 57 (85.1, 0.9955) | q75 27 | q85 70 | 47.4% |
| photo/camera-portrait | 0.51 | 0.35 | WEBP_LOSSLESS | WEBP_LOSSLESS | 1759 | 1472 | 353 (88.1, 0.9887) | q90 143 | q80 173 | 0.0% |
| photo/camera-street-crowd | 0.86 | 0.20 | WEBP_LOSSLESS | WEBP_LOSSLESS | 2412 | 2116 | 548 (91.0, 0.9913) | q85 195 | q75 252 | 0.0% |
| photo/fullscreen-glitter | 1.00 | 0.00 | WEBP_LOSSLESS | PNG | 4854 | 4675 | 1546 (86.8, 0.9609) | q85 787 | q85 842 | -3.7% |
| photo/lockscreen-festival | 0.98 | 0.09 | WEBP_LOSSLESS | WEBP_LOSSLESS | 3204 | 2863 | 801 (89.2, 0.9845) | q90 368 | q80 364 | 0.0% |
| photo/viewer-landscape-carts | 0.14 | 0.84 | PNG | PNG | 729 | 1341 | 245 (85.1, 0.9948) | q80 93 | q80 148 | 0.0% |
| photo/viewer-landscape-van | 0.27 | 0.74 | PNG | PNG | 1031 | 1468 | 299 (86.6, 0.9893) | q85 105 | q80 158 | 0.0% |
| photo/viewer-portrait-cap | 0.23 | 0.76 | PNG | PNG | 801 | 1258 | 151 (91.2, 0.9958) | q80 40 | q70 70 | 0.0% |
| photo/viewer-portrait-dark | 0.41 | 0.52 | WEBP_LOSSLESS | WEBP_LOSSLESS | 1836 | 1613 | 442 (89.5, 0.9885) | q90 189 | q85 199 | 0.0% |
| mixed/article | 0.20 | 0.72 | PNG | WEBP_LOSSLESS | 1280 | 1118 | 502 (92.4, 0.9973) | q80 206 | q80 329 | 14.5% |
| mixed/chat-photos | 0.20 | 0.75 | PNG | PNG | 855 | 892 | 201 (88.2, 0.9929) | q85 69 | q80 123 | 0.0% |
| mixed/feed | 0.51 | 0.47 | WEBP_LOSSLESS | PNG | 1728 | 1655 | 399 (86.6, 0.9817) | q90 155 | q85 208 | -4.2% |
| mixed/gallery-grid | 0.75 | 0.28 | WEBP_LOSSLESS | WEBP_LOSSLESS | 3309 | 2829 | 966 (86.0, 0.9864) | q90 505 | q90 628 | 0.0% |
| mixed/home-wallpaper | 0.88 | 0.15 | WEBP_LOSSLESS | PNG | 2491 | 2434 | 628 (80.6, 0.9837) | q100 628 | q95 617 | -2.3% |
| mixed/music | 0.36 | 0.33 | PNG | PNG | 1583 | 1455 | 491 (87.0, 0.9930) | q90 265 | q90 318 | 0.0% |
| mixed/shop | 0.19 | 0.75 | PNG | PNG | 988 | 944 | 280 (88.3, 0.9929) | q85 109 | q80 170 | 0.0% |

## WebP lossy quality sweep

Share of images passing the quality gate, and median size relative to the lossless winner.

| Quality | static pass | static size | photo pass | photo size | mixed pass | mixed size |
|--:|--:|--:|--:|--:|--:|--:|
| 70 | 8/12 | 0.27 | 0/8 | 0.06 | 0/7 | 0.06 |
| 75 | 10/12 | 0.28 | 0/8 | 0.06 | 0/7 | 0.07 |
| 80 | 12/12 | 0.32 | 2/8 | 0.08 | 1/7 | 0.09 |
| 85 | 12/12 | 0.36 | 5/8 | 0.09 | 3/7 | 0.11 |
| 90 | 12/12 | 0.42 | 8/8 | 0.13 | 6/7 | 0.14 |
| 95 | 12/12 | 0.53 | 8/8 | 0.19 | 6/7 | 0.20 |
| 100 | 12/12 | 0.63 | 8/8 | 0.28 | 7/7 | 0.28 |

## Lossless: PNG vs WebP lossless effort

Median size relative to PNG and median encode time (ms).

| Setting | static size | static ms | photo size | photo ms | mixed size | mixed ms |
|---|--:|--:|--:|--:|--:|--:|
| PNG | 1.00 | 148 | 1.00 | 638 | 1.00 | 387 |
| WebP lossless 0 | 1.84 | 89 | 0.93 | 120 | 0.98 | 93 |
| WebP lossless 25 | 1.83 | 94 | 0.93 | 126 | 0.98 | 102 |
| WebP lossless 50 | 1.77 | 89 | 0.93 | 162 | 0.96 | 133 |
| WebP lossless 75 | 1.65 | 106 | 0.93 | 334 | 0.96 | 207 |
| WebP lossless 100 | 1.19 | 119 | 0.91 | 662 | 0.89 | 396 |

## JPEG shadow run

JPEG against WebP lossy at equal quality (smallest passing setting of each), then the usual lossy-gain rule against lossless.

| Image | Class | best WebP lossy | best JPEG | Shadow winner |
|---|---|---|---|---|
| static/app-draw | static | q70 36 KiB | q70 92 KiB | WEBP_LOSSY q70 |
| static/app-editor | static | q70 48 KiB | q75 130 KiB | WEBP_LOSSY q70 |
| static/app-setup | static | q70 50 KiB | q80 131 KiB | WEBP_LOSSY q70 |
| static/chart-light | static | q70 23 KiB | q75 70 KiB | WEBP_LOSSY q70 |
| static/chat-dark | static | q80 67 KiB | q85 155 KiB | WEBP_LOSSY q80 |
| static/code-dark | static | q70 47 KiB | q80 107 KiB | WEBP_LOSSY q70 |
| static/desktop-dark-crop | static | q75 146 KiB | q90 349 KiB | WEBP_LOSSY q75 |
| static/gmessages | static | q70 58 KiB | q70 137 KiB | WEBP_LOSSY q70 |
| static/imessage | static | q80 82 KiB | q90 220 KiB | WEBP_LOSSY q80 |
| static/inbox-light | static | q70 81 KiB | q75 164 KiB | WEBP_LOSSY q70 |
| static/settings-light | static | q70 57 KiB | q70 111 KiB | WEBP_LOSSY q70 |
| static/wiki-crop | static | q75 27 KiB | q85 70 KiB | WEBP_LOSSY q75 |
| photo/camera-portrait | photo | q90 143 KiB | q80 173 KiB | WEBP_LOSSY q90 |
| photo/camera-street-crowd | photo | q85 195 KiB | q75 252 KiB | WEBP_LOSSY q85 |
| photo/fullscreen-glitter | photo | q85 787 KiB | q85 842 KiB | WEBP_LOSSY q85 |
| photo/lockscreen-festival | photo | q90 368 KiB | q80 364 KiB | JPEG q80 |
| photo/viewer-landscape-carts | photo | q80 93 KiB | q80 148 KiB | WEBP_LOSSY q80 |
| photo/viewer-landscape-van | photo | q85 105 KiB | q80 158 KiB | WEBP_LOSSY q85 |
| photo/viewer-portrait-cap | photo | q80 40 KiB | q70 70 KiB | WEBP_LOSSY q80 |
| photo/viewer-portrait-dark | photo | q90 189 KiB | q85 199 KiB | WEBP_LOSSY q90 |
| mixed/article | mixed | q80 206 KiB | q80 329 KiB | WEBP_LOSSY q80 |
| mixed/chat-photos | mixed | q85 69 KiB | q80 123 KiB | WEBP_LOSSY q85 |
| mixed/feed | mixed | q90 155 KiB | q85 208 KiB | WEBP_LOSSY q90 |
| mixed/gallery-grid | mixed | q90 505 KiB | q90 628 KiB | WEBP_LOSSY q90 |
| mixed/home-wallpaper | mixed | q100 628 KiB | q95 617 KiB | JPEG q95 |
| mixed/music | mixed | q90 265 KiB | q90 318 KiB | WEBP_LOSSY q90 |
| mixed/shop | mixed | q85 109 KiB | q80 170 KiB | WEBP_LOSSY q85 |

**JPEG would win on 2 of 27 images**: photo/lockscreen-festival, mixed/home-wallpaper.
