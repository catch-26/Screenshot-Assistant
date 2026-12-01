# Format benchmark

Measures PNG, WebP and JPEG with Android's own encoders on the corpus in `corpus/` and checks the Auto format classifier against the result. Spec, rules and when to rerun: `docs/auto-format.md`.

- `corpus/`: test screenshots (lossless WebP) and `SOURCES.md`.
- `tools/build_corpus.py`: rebuilds the corpus (cloud session with Playwright).
- `tools/run_on_emulator.sh`, `app/src/androidTest/.../benchmark/FormatBenchmarkTest.kt`: the encode run on an emulator.
- `tools/analyze.py`, `tools/policy.json`: quality scores, oracle, classifier report.
- Results are not kept in the repository: the `Format benchmark` workflow (run by hand from the Actions tab) uploads them as the artifact `format-benchmark-results`, one folder per API level. The numbers that decisions rest on are recorded in `docs/compression-quality.md`.
