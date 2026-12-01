# Size vs quality, api34, Android encoders

## Overview: lossless against q95 and q100

Medians. Size relative to the smallest lossless file of each image. Plot: `overview.png`.

| Class | Setting | SSIMULACRA2 | SSIM | size | KiB |
|---|---|--:|--:|--:|--:|
| UI | PNG | 100.0 | 1.000 | 1.00 | 216 |
| UI | WebP lossless | 100.0 | 1.000 | 1.65 | 415 |
| UI | JPEG q100 | 91.2 | 0.998 | 1.50 | 312 |
| UI | JPEG q95 | 90.0 | 0.996 | 1.03 | 216 |
| UI | WebP q100 | 90.3 | 0.998 | 0.63 | 121 |
| UI | WebP q95 | 88.8 | 0.997 | 0.53 | 103 |
| photo | PNG | 100.0 | 1.000 | 1.08 | 1797 |
| photo | WebP lossless | 100.0 | 1.000 | 1.00 | 1542 |
| photo | JPEG q100 | 92.9 | 0.996 | 0.56 | 913 |
| photo | JPEG q95 | 89.8 | 0.989 | 0.28 | 419 |
| photo | WebP q100 | 88.6 | 0.989 | 0.28 | 398 |
| photo | WebP q95 | 86.2 | 0.987 | 0.19 | 262 |
| mixed | PNG | 100.0 | 1.000 | 1.05 | 1583 |
| mixed | WebP lossless | 100.0 | 1.000 | 1.00 | 1455 |
| mixed | JPEG q100 | 89.5 | 0.994 | 0.62 | 965 |
| mixed | JPEG q95 | 87.7 | 0.986 | 0.31 | 470 |
| mixed | WebP q100 | 87.0 | 0.993 | 0.30 | 491 |
| mixed | WebP q95 | 85.3 | 0.991 | 0.21 | 381 |
| all | PNG | 100.0 | 1.000 | 1.00 | 801 |
| all | WebP lossless | 100.0 | 1.000 | 1.04 | 1040 |
| all | JPEG q100 | 90.8 | 0.996 | 0.65 | 533 |
| all | JPEG q95 | 88.7 | 0.993 | 0.37 | 291 |
| all | WebP q100 | 88.2 | 0.995 | 0.34 | 245 |
| all | WebP q95 | 87.2 | 0.994 | 0.26 | 182 |

## Every lossy setting

Lossy settings against the quality tiers of SSIMULACRA2. Cells: images at or above the tier, and median size relative to the smallest lossless file (PNG or WebP lossless). Plot: `quality.png`.

| Setting | Class | median SSIMULACRA2 | worst | >= 90 | >= 85 | >= 80 | median size |
|---|---|--:|--:|--:|--:|--:|--:|
| WebP lossy q70 | static | 81.0 | 78.2 | 0/12 | 1/12 | 8/12 | 0.27 |
| WebP lossy q75 | static | 82.7 | 78.9 | 0/12 | 1/12 | 10/12 | 0.28 |
| WebP lossy q80 | static | 84.4 | 80.1 | 0/12 | 4/12 | 12/12 | 0.32 |
| WebP lossy q85 | static | 86.2 | 81.2 | 0/12 | 8/12 | 12/12 | 0.36 |
| WebP lossy q90 | static | 88.3 | 82.2 | 1/12 | 10/12 | 12/12 | 0.42 |
| WebP lossy q95 | static | 88.8 | 82.5 | 3/12 | 10/12 | 12/12 | 0.53 |
| WebP lossy q100 | static | 90.3 | 83.5 | 6/12 | 11/12 | 12/12 | 0.63 |
| WebP lossy q70 | photo | 74.0 | 63.9 | 0/8 | 0/8 | 0/8 | 0.06 |
| WebP lossy q75 | photo | 75.4 | 66.8 | 0/8 | 0/8 | 0/8 | 0.06 |
| WebP lossy q80 | photo | 78.7 | 71.5 | 0/8 | 0/8 | 2/8 | 0.08 |
| WebP lossy q85 | photo | 81.3 | 76.6 | 0/8 | 1/8 | 5/8 | 0.09 |
| WebP lossy q90 | photo | 83.9 | 81.8 | 0/8 | 2/8 | 8/8 | 0.13 |
| WebP lossy q95 | photo | 86.2 | 84.5 | 0/8 | 7/8 | 8/8 | 0.19 |
| WebP lossy q100 | photo | 88.6 | 85.1 | 2/8 | 8/8 | 8/8 | 0.28 |
| WebP lossy q70 | mixed | 67.6 | 65.7 | 0/7 | 0/7 | 0/7 | 0.07 |
| WebP lossy q75 | mixed | 68.9 | 68.0 | 0/7 | 0/7 | 0/7 | 0.08 |
| WebP lossy q80 | mixed | 74.5 | 72.1 | 0/7 | 0/7 | 1/7 | 0.10 |
| WebP lossy q85 | mixed | 78.7 | 72.5 | 0/7 | 0/7 | 3/7 | 0.12 |
| WebP lossy q90 | mixed | 82.5 | 77.8 | 0/7 | 3/7 | 6/7 | 0.15 |
| WebP lossy q95 | mixed | 85.3 | 79.9 | 1/7 | 5/7 | 6/7 | 0.21 |
| WebP lossy q100 | mixed | 87.0 | 80.6 | 1/7 | 6/7 | 7/7 | 0.30 |
| JPEG q70 | static | 78.7 | 70.2 | 0/12 | 0/12 | 3/12 | 0.54 |
| JPEG q75 | static | 80.3 | 72.8 | 0/12 | 0/12 | 6/12 | 0.58 |
| JPEG q80 | static | 82.1 | 75.6 | 0/12 | 0/12 | 8/12 | 0.63 |
| JPEG q85 | static | 84.8 | 79.2 | 0/12 | 6/12 | 10/12 | 0.70 |
| JPEG q90 | static | 87.3 | 81.8 | 0/12 | 8/12 | 12/12 | 0.82 |
| JPEG q95 | static | 90.0 | 84.0 | 6/12 | 11/12 | 12/12 | 1.03 |
| JPEG q98 | static | 91.1 | 84.8 | 7/12 | 11/12 | 12/12 | 1.26 |
| JPEG q100 | static | 91.2 | 85.0 | 7/12 | 11/12 | 12/12 | 1.50 |
| JPEG q70 | photo | 75.5 | 72.3 | 0/8 | 0/8 | 1/8 | 0.11 |
| JPEG q75 | photo | 77.9 | 75.5 | 0/8 | 0/8 | 2/8 | 0.12 |
| JPEG q80 | photo | 80.4 | 78.9 | 0/8 | 0/8 | 6/8 | 0.13 |
| JPEG q85 | photo | 82.8 | 81.6 | 0/8 | 2/8 | 8/8 | 0.15 |
| JPEG q90 | photo | 86.0 | 84.2 | 0/8 | 5/8 | 8/8 | 0.19 |
| JPEG q95 | photo | 89.8 | 85.6 | 4/8 | 8/8 | 8/8 | 0.28 |
| JPEG q98 | photo | 92.3 | 86.0 | 5/8 | 8/8 | 8/8 | 0.40 |
| JPEG q100 | photo | 92.9 | 86.1 | 5/8 | 8/8 | 8/8 | 0.56 |
| JPEG q70 | mixed | 73.1 | 68.9 | 0/7 | 0/7 | 0/7 | 0.12 |
| JPEG q75 | mixed | 76.3 | 71.8 | 0/7 | 0/7 | 0/7 | 0.13 |
| JPEG q80 | mixed | 78.8 | 74.2 | 0/7 | 0/7 | 3/7 | 0.14 |
| JPEG q85 | mixed | 81.5 | 76.8 | 0/7 | 0/7 | 4/7 | 0.17 |
| JPEG q90 | mixed | 84.7 | 79.2 | 0/7 | 3/7 | 6/7 | 0.22 |
| JPEG q95 | mixed | 87.7 | 80.9 | 1/7 | 6/7 | 7/7 | 0.31 |
| JPEG q98 | mixed | 89.3 | 81.4 | 2/7 | 6/7 | 7/7 | 0.43 |
| JPEG q100 | mixed | 89.5 | 81.6 | 2/7 | 6/7 | 7/7 | 0.62 |
