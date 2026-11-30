package de.paradox.screenshotassistant.benchmark

import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.os.Build
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import de.paradox.screenshotassistant.image.AutoFormat
import de.paradox.screenshotassistant.image.Encoding
import org.json.JSONObject
import org.junit.Assume.assumeTrue
import org.junit.Test
import org.junit.runner.RunWith
import java.io.ByteArrayOutputStream
import java.io.File

// Encodes the benchmark corpus with the device's own encoders. Runs only with the runner argument benchmark=true.
// Spec and pipeline: docs/auto-format.md. Output: files/benchmark in the app's internal storage.
@RunWith(AndroidJUnit4::class)
class FormatBenchmarkTest {

    private class Setting(val format: Bitmap.CompressFormat, val name: String, val quality: Int, val keep: Boolean)

    private val settings = buildList {
        add(Setting(Bitmap.CompressFormat.PNG, "png", 100, false))
        listOf(0, 25, 50, 75, 100).forEach { add(Setting(Bitmap.CompressFormat.WEBP_LOSSLESS, "webp_lossless", it, false)) }
        listOf(70, 75, 80, 85, 90, 95, 100).forEach { add(Setting(Bitmap.CompressFormat.WEBP_LOSSY, "webp_lossy", it, true)) }
        listOf(70, 75, 80, 85, 90, 95, 98, 100).forEach { add(Setting(Bitmap.CompressFormat.JPEG, "jpeg", it, true)) }
    }

    @Test
    fun benchmark() {
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        assumeTrue(InstrumentationRegistry.getArguments().getString("benchmark") == "true")
        val assets = instrumentation.context.assets
        val out = File(instrumentation.targetContext.filesDir, "benchmark").apply { deleteRecursively() }
        val encodedDir = File(out, "encoded").apply { mkdirs() }
        val runs = InstrumentationRegistry.getArguments().getString("runs")?.toInt() ?: 3

        val encodes = StringBuilder("image,class,width,height,format,quality,bytes,ms_median,ms_min\n")
        val decisions = StringBuilder("image,class,width,height,flat,photo_area,colors,choice,classify_ms_median\n")
        val images = listOf("static", "photo", "mixed").flatMap { group ->
            assets.list(group).orEmpty().filter { it.endsWith(".webp") }.sorted().map { "$group/$it" }
        }
        for (path in images) {
            val group = path.substringBefore('/')
            val name = path.removeSuffix(".webp")
            val image = assets.open(path).use {
                BitmapFactory.decodeStream(it, null, BitmapFactory.Options().apply { inPreferredConfig = Bitmap.Config.ARGB_8888 })
            } ?: error("Could not decode $path")
            val size = "${image.width},${image.height}"

            repeat(WARM_UP) { AutoFormat.features(image) }
            val classifyTimes = List(9) { timed { AutoFormat.features(image) }.second }
            val features = AutoFormat.features(image)
            decisions.append("$name,$group,$size,${features.flat},${features.photoArea},${features.colors},")
                .append("${AutoFormat.choose(features).name},${median(classifyTimes)}\n")

            val buffer = ByteArrayOutputStream(image.byteCount / 2)
            for (setting in settings) {
                val times = (0..runs).map {
                    buffer.reset()
                    timed { check(image.compress(setting.format, setting.quality, buffer)) }.second
                }.drop(1)
                encodes.append("$name,$group,$size,${setting.name},${setting.quality},${buffer.size()},${median(times)},${times.min()}\n")
                if (setting.keep) {
                    val ext = if (setting.format == Bitmap.CompressFormat.JPEG) "jpg" else "webp"
                    File(encodedDir, "${name.replace("/", "__")}__${setting.name}_${setting.quality}.$ext").writeBytes(buffer.toByteArray())
                }
            }
            image.recycle()
        }

        File(out, "encodes.csv").writeText(encodes.toString())
        File(out, "decisions.csv").writeText(decisions.toString())
        File(out, "meta.json").writeText(meta(runs).toString(2))
        File(out, "done").writeText("ok")
    }

    private fun meta(runs: Int) = JSONObject().apply {
        put("api_level", Build.VERSION.SDK_INT)
        put("release", Build.VERSION.RELEASE)
        put("fingerprint", Build.FINGERPRINT)
        put("abi", Build.SUPPORTED_ABIS.firstOrNull())
        put("runs", runs)
        put("timestamp_ms", System.currentTimeMillis())
        put("classifier", JSONObject().apply {
            put("row_step", AutoFormat.ROW_STEP)
            put("tile", AutoFormat.TILE)
            put("tile_flat_max", AutoFormat.TILE_FLAT_MAX.toDouble())
            put("tile_colors_min", AutoFormat.TILE_COLORS_MIN)
            put("lossy_area", AutoFormat.LOSSY_AREA.toDouble())
            put("png_area_max", AutoFormat.PNG_AREA_MAX.toDouble())
            put("color_cap", AutoFormat.COLOR_CAP)
        })
        put("encodings", JSONObject().apply {
            Encoding.entries.forEach { put(it.name, it.quality) }
        })
    }

    private inline fun <T> timed(block: () -> T): Pair<T, Double> {
        val start = System.nanoTime()
        val result = block()
        return result to (System.nanoTime() - start) / 1e6
    }

    private companion object {
        // The first image also warms up the JIT, which otherwise shows up as a 30 to 230 ms outlier.
        const val WARM_UP = 20
    }

    private fun median(values: List<Double>): Double = values.sorted().let { (it[(it.size - 1) / 2] + it[it.size / 2]) / 2 }
}
