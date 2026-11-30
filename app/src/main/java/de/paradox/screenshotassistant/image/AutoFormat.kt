package de.paradox.screenshotassistant.image

import android.graphics.Bitmap

// Reads one full row of ARGB pixels; lets the classifier run on a Bitmap in the app and on arrays in tests.
fun interface PixelRows {
    fun read(y: Int, out: IntArray)
}

data class AutoFeatures(val flat: Float, val photoArea: Float, val colors: Int)

// Auto never picks JPEG; see the JPEG shadow run in docs/auto-format.md.
enum class AutoChoice {
    PNG,
    WEBP_LOSSLESS,
    WEBP_LOSSY;

    val encoding: Encoding
        get() = when (this) {
            PNG -> Encoding.PNG
            WEBP_LOSSLESS -> Encoding.WEBP_LOSSLESS
            WEBP_LOSSY -> Encoding.WEBP_LOSSY
        }
}

// Picks the format for Auto from a sparse sample of rows, never by trial encoding. Spec: docs/auto-format.md.
object AutoFormat {
    const val ROW_STEP = 8
    const val TILE = 64
    const val TILE_FLAT_MAX = 0.35F
    const val TILE_COLORS_MIN = 48
    const val LOSSY_AREA = 0.10F
    const val PNG_AREA_MAX = 0.05F
    const val COLOR_CAP = 4096

    private const val TILE_COLOR_CAP = 256

    fun choose(features: AutoFeatures): AutoChoice = when {
        features.photoArea >= LOSSY_AREA -> AutoChoice.WEBP_LOSSY
        features.photoArea <= PNG_AREA_MAX -> AutoChoice.PNG
        else -> AutoChoice.WEBP_LOSSLESS
    }

    fun choose(image: Bitmap): Encoding = choose(features(image)).encoding

    fun features(image: Bitmap): AutoFeatures {
        val source = if (image.config == Bitmap.Config.HARDWARE) image.copy(Bitmap.Config.ARGB_8888, false) else image
        return features(source.width, source.height) { y, out -> source.getPixels(out, 0, source.width, 0, y, source.width, 1) }
    }

    fun features(width: Int, height: Int, rows: PixelRows): AutoFeatures {
        if (width < 2 || height < 1) {
            return AutoFeatures(1F, 0F, 1)
        }
        val row = IntArray(width)
        val colors = ColorSet(COLOR_CAP)
        val tileColumns = (width + TILE - 1) / TILE
        val tileColors = Array(tileColumns) { ColorSet(TILE_COLOR_CAP) }
        val tilePairs = IntArray(tileColumns)
        val tileEqual = IntArray(tileColumns)
        var pairs = 0L
        var equal = 0L
        var tiles = 0
        var photoTiles = 0
        var tileRow = -1

        fun closeTileRow() {
            for (t in 0 until tileColumns) {
                if (tilePairs[t] > 0) {
                    tiles++
                    val tileFlat = tileEqual[t].toFloat() / tilePairs[t]
                    if (tileFlat < TILE_FLAT_MAX && tileColors[t].size >= TILE_COLORS_MIN) {
                        photoTiles++
                    }
                }
                tilePairs[t] = 0
                tileEqual[t] = 0
                tileColors[t].clear()
            }
        }

        var y = ROW_STEP / 2
        while (y < height) {
            if (y / TILE != tileRow) {
                closeTileRow()
                tileRow = y / TILE
            }
            rows.read(y, row)
            var previous = row[0] or OPAQUE
            colors.add(previous)
            tileColors[0].add(previous)
            for (x in 1 until width) {
                val pixel = row[x] or OPAQUE
                val tile = x / TILE
                colors.add(pixel)
                tileColors[tile].add(pixel)
                tilePairs[tile]++
                if (pixel == previous) {
                    tileEqual[tile]++
                    equal++
                }
                pairs++
                previous = pixel
            }
            y += ROW_STEP
        }
        closeTileRow()
        return AutoFeatures(
            flat = if (pairs == 0L) 1F else equal.toFloat() / pairs,
            photoArea = if (tiles == 0) 0F else photoTiles.toFloat() / tiles,
            colors = colors.size
        )
    }

    private const val OPAQUE = 0xFF000000.toInt()
}

// Counts distinct colours up to a cap with open addressing; adding stops once the cap is reached.
private class ColorSet(private val cap: Int) {
    private val slots = IntArray(Integer.highestOneBit(cap * 2 - 1) shl 1)
    private val mask = slots.size - 1
    var size = 0
        private set

    // Stored colours are opaque, so 0 marks an empty slot.
    fun add(color: Int) {
        if (size >= cap) return
        var i = (color * -0x61c88647 ushr 7) and mask
        while (true) {
            val slot = slots[i]
            if (slot == color) return
            if (slot == 0) {
                slots[i] = color
                size++
                return
            }
            i = (i + 1) and mask
        }
    }

    fun clear() {
        if (size > 0) {
            slots.fill(0)
            size = 0
        }
    }
}
