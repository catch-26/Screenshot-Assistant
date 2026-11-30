# Format benchmark

Measures PNG, WebP and JPEG with Android's own encoders on the corpus in `corpus/` and checks the Auto format classifier against the result. Spec, rules and when to rerun: `docs/auto-format.md`.

- `corpus/`: test screenshots (lossless WebP) and `SOURCES.md`.
- `tools/build_corpus.py`: rebuilds the corpus (cloud session with Playwright).
- `tools/run_on_emulator.sh`, `app/src/androidTest/.../benchmark/FormatBenchmarkTest.kt`: the encode run on an emulator.
- `tools/analyze.py`, `tools/policy.json`: quality scores, oracle, classifier report.
- `results/api<NN>/`: committed results per Android API level, written by the `Format benchmark` workflow.
