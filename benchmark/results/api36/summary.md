# Format benchmark, API 36 (Android 16)

Analyzed 2026-11-30T23:20:08+00:00 at commit `754c16a58268`. Device: `google/sdk_gphone64_x86_64/emu64xa:16/BE2A.250530.026.F3/13894323:userdebug/dev-keys`.
App settings: WebP lossy quality **90**, WebP lossless effort **75**. Policy: ssimulacra2 >= 80, PNG margin 10%, lossy gain 80%, time budget 1500 ms. Rules: `docs/auto-format.md`.

## Classifier

- **Agreement with oracle: 24/27**
- **Size regret** (chosen / oracle - 1; negative means smaller than the oracle but against the policy): mean -4.2%, worst 47.4%
- **Gate violations:** 1
- **Classifier time:** median 4.99 ms, max 25.09 ms (emulator)
- **Best `LOSSY_AREA` range on this corpus:** 0.02 to 0.13 (3 disagreements, 1 gate violations); current 0.10

| Class | Images | Oracle PNG | Oracle WebP lossless | Oracle WebP lossy | Classifier agrees | JPEG would win |
|---|--:|--:|--:|--:|--:|--:|
| static | 12 | 11 | 1 | 0 | 11 | 0 |
| photo | 8 | 0 | 0 | 8 | 8 | 1 |
| mixed | 7 | 1 | 1 | 5 | 5 | 0 |

## Per image

Sizes in KiB. `best` columns: smallest setting of the grid that passes the quality gate.

| Image | photo_area | flat | Auto | Oracle | PNG | WebP LL | WebP q90 (SSIMULACRA2, SSIM) | best WebP lossy | best JPEG | regret |
|---|--:|--:|---|---|--:|--:|--:|---|---|--:|
| static/app-draw | 0.00 | 0.95 | PNG | PNG | 225 | 399 | 61 (88.1, 0.9954) | q70 36 | q70 92 | 0.0% |
| static/app-editor | 0.00 | 0.94 | PNG | PNG | 258 | 320 | 74 (89.2, 0.9982) | q70 48 | q75 130 | 0.0% |
| static/app-setup | 0.00 | 0.97 | PNG | PNG | 147 | 277 | 75 (87.0, 0.9946) | q70 50 | q80 131 | 0.0% |
| static/chart-light | 0.00 | 0.76 | PNG | PNG | 122 | 420 | 35 (89.3, 0.9959) | q70 23 | q75 70 | 0.0% |
| static/chat-dark | 0.00 | 0.97 | PNG | PNG | 193 | 296 | 89 (85.2, 0.9967) | q80 67 | q85 155 | 0.0% |
| static/code-dark | 0.00 | 0.97 | PNG | PNG | 172 | 575 | 75 (88.4, 0.9977) | q70 47 | q80 107 | 0.0% |
| static/desktop-dark-crop | 0.02 | 0.89 | PNG | PNG | 427 | 423 | 209 (86.5, 0.9983) | q75 146 | q90 349 | 0.0% |
| static/gmessages | 0.00 | 0.96 | PNG | PNG | 349 | 1040 | 87 (89.7, 0.9985) | q70 58 | q70 137 | 0.0% |
| static/imessage | 0.02 | 0.88 | PNG | PNG | 433 | 640 | 109 (82.2, 0.9879) | q80 82 | q90 220 | 0.0% |
| static/inbox-light | 0.00 | 0.96 | PNG | PNG | 278 | 411 | 123 (89.5, 0.9988) | q70 81 | q75 164 | 0.0% |
| static/settings-light | 0.00 | 0.97 | PNG | PNG | 206 | 492 | 85 (90.0, 0.9991) | q70 57 | q70 111 | 0.0% |
| static/wiki-crop | 0.02 | 0.96 | PNG | WEBP_LOSSLESS | 123 | 83 | 37 (84.4, 0.9951) | q75 27 | q85 70 | 47.4% |
| photo/camera-portrait | 0.51 | 0.35 | WEBP_LOSSY | WEBP_LOSSY | 1759 | 1472 | 143 (81.8, 0.9823) | q90 143 | q80 173 | 0.0% |
| photo/camera-street-crowd | 0.86 | 0.20 | WEBP_LOSSY | WEBP_LOSSY | 2412 | 2116 | 259 (86.7, 0.9841) | q85 195 | q75 252 | 0.0% |
| photo/fullscreen-glitter | 1.00 | 0.00 | WEBP_LOSSY | WEBP_LOSSY | 4854 | 4675 | 947 (83.5, 0.9481) | q85 787 | q85 842 | 0.0% |
| photo/lockscreen-festival | 0.98 | 0.09 | WEBP_LOSSY | WEBP_LOSSY | 3204 | 2863 | 368 (83.9, 0.9697) | q90 368 | q80 364 | 0.0% |
| photo/viewer-landscape-carts | 0.14 | 0.84 | WEBP_LOSSY | WEBP_LOSSY | 729 | 1341 | 137 (83.9, 0.9928) | q80 93 | q80 148 | 0.0% |
| photo/viewer-landscape-van | 0.27 | 0.74 | WEBP_LOSSY | WEBP_LOSSY | 1031 | 1468 | 140 (84.1, 0.9853) | q85 105 | q80 158 | 0.0% |
| photo/viewer-portrait-cap | 0.23 | 0.76 | WEBP_LOSSY | WEBP_LOSSY | 801 | 1258 | 63 (87.4, 0.9936) | q80 40 | q70 70 | 0.0% |
| photo/viewer-portrait-dark | 0.41 | 0.52 | WEBP_LOSSY | WEBP_LOSSY | 1836 | 1613 | 189 (81.9, 0.9763) | q90 189 | q85 199 | 0.0% |
| mixed/article | 0.20 | 0.72 | WEBP_LOSSY | WEBP_LOSSLESS | 1280 | 1118 | 297 (87.4, 0.9938) | q80 206 | q80 329 | -73.4% |
| mixed/chat-photos | 0.20 | 0.75 | WEBP_LOSSY | WEBP_LOSSY | 855 | 892 | 91 (85.2, 0.9900) | q85 69 | q80 123 | 0.0% |
| mixed/feed | 0.51 | 0.47 | WEBP_LOSSY | WEBP_LOSSY | 1728 | 1655 | 155 (82.1, 0.9764) | q90 155 | q85 208 | 0.0% |
| mixed/gallery-grid | 0.75 | 0.28 | WEBP_LOSSY | WEBP_LOSSY | 3309 | 2829 | 505 (82.5, 0.9771) | q90 505 | q90 628 | 0.0% |
| mixed/home-wallpaper | 0.88 | 0.15 | WEBP_LOSSY | PNG | 2491 | 2434 | 302 (77.8, 0.9710) | q100 628 | q95 617 | -87.9% |
| mixed/music | 0.36 | 0.33 | WEBP_LOSSY | WEBP_LOSSY | 1583 | 1455 | 265 (81.6, 0.9838) | q90 265 | q90 318 | 0.0% |
| mixed/shop | 0.19 | 0.75 | WEBP_LOSSY | WEBP_LOSSY | 988 | 944 | 140 (85.9, 0.9896) | q85 109 | q80 170 | 0.0% |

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
| PNG | 1.00 | 214 | 1.00 | 595 | 1.00 | 358 |
| WebP lossless 0 | 1.84 | 68 | 0.93 | 106 | 0.98 | 77 |
| WebP lossless 25 | 1.83 | 80 | 0.93 | 111 | 0.98 | 81 |
| WebP lossless 50 | 1.77 | 91 | 0.93 | 153 | 0.96 | 115 |
| WebP lossless 75 | 1.65 | 72 | 0.93 | 313 | 0.96 | 205 |
| WebP lossless 100 | 1.19 | 100 | 0.91 | 606 | 0.89 | 414 |

## JPEG shadow run

JPEG against WebP lossy at equal quality (smallest passing setting of each), then the usual lossy-gain rule against lossless.

| Image | Class | best WebP lossy | best JPEG | Shadow winner |
|---|---|---|---|---|
| static/app-draw | static | q70 36 KiB | q70 92 KiB | WEBP_LOSSY q70 |
| static/app-editor | static | q70 48 KiB | q75 130 KiB | WEBP_LOSSY q70 |
| static/app-setup | static | q70 50 KiB | q80 131 KiB | PNG q100 |
| static/chart-light | static | q70 23 KiB | q75 70 KiB | WEBP_LOSSY q70 |
| static/chat-dark | static | q80 67 KiB | q85 155 KiB | PNG q100 |
| static/code-dark | static | q70 47 KiB | q80 107 KiB | PNG q100 |
| static/desktop-dark-crop | static | q75 146 KiB | q90 349 KiB | PNG q100 |
| static/gmessages | static | q70 58 KiB | q70 137 KiB | WEBP_LOSSY q70 |
| static/imessage | static | q80 82 KiB | q90 220 KiB | WEBP_LOSSY q80 |
| static/inbox-light | static | q70 81 KiB | q75 164 KiB | PNG q100 |
| static/settings-light | static | q70 57 KiB | q70 111 KiB | PNG q100 |
| static/wiki-crop | static | q75 27 KiB | q85 70 KiB | WEBP_LOSSLESS q75 |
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
| mixed/home-wallpaper | mixed | q100 628 KiB | q95 617 KiB | PNG q100 |
| mixed/music | mixed | q90 265 KiB | q90 318 KiB | WEBP_LOSSY q90 |
| mixed/shop | mixed | q85 109 KiB | q80 170 KiB | WEBP_LOSSY q85 |

**JPEG would win on 1 of 27 images**: photo/lockscreen-festival.
