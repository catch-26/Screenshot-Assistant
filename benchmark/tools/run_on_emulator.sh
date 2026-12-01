#!/usr/bin/env bash
set -euo pipefail
out="$1"
runs="${RUNS:-3}"
adb install -r app/build/outputs/apk/debug/app-debug.apk
adb install -r app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk
adb shell am instrument -w -e benchmark true -e runs "$runs" -e class de.paradox.screenshotassistant.benchmark.FormatBenchmarkTest de.paradox.screenshotassistant.test/androidx.test.runner.AndroidJUnitRunner | tee instrument.log
grep -q "OK (1 test)" instrument.log
mkdir -p "$out"
adb exec-out run-as de.paradox.screenshotassistant tar -cf - -C files benchmark | tar -xf - -C "$out"
test -f "$out/benchmark/done"
