package de.paradox.screenshotassistant.image

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import kotlin.random.Random

class AutoFormatTest {

    private val width = 1080
    private val height = 2400

    private fun features(pixel: (x: Int, y: Int) -> Int) = AutoFormat.features(width, height) { y, out ->
        for (x in out.indices) out[x] = pixel(x, y)
    }

    private fun noise(x: Int, y: Int): Int {
        val r = Random(x * 7919 + y * 104729)
        return (0xFF shl 24) or (r.nextInt(256) shl 16) or (r.nextInt(256) shl 8) or r.nextInt(256)
    }

    @Test
    fun plainUiIsLossless() {
        val result = features { x, y -> if ((y / 40) % 3 == 0 && x in 40..600) 0xFF202124.toInt() else 0xFFFBF8FF.toInt() }
        assertEquals(0F, result.photoArea)
        assertTrue(result.flat > 0.9F)
        assertEquals(AutoChoice.PNG, AutoFormat.choose(result))
    }

    @Test
    fun fullScreenPhotoIsWebp() {
        val result = features(::noise)
        assertEquals(1F, result.photoArea)
        assertTrue(result.flat < 0.01F)
        assertEquals(AutoChoice.WEBP_LOSSLESS, AutoFormat.choose(result))
    }

    @Test
    fun smallPhotoInUiStaysLossless() {
        val result = features { x, y -> if (y in 600..700 && x < 200) noise(x, y) else 0xFFFFFFFF.toInt() }
        assertTrue(result.photoArea > 0F)
        assertEquals(AutoChoice.PNG, AutoFormat.choose(result))
    }

    @Test
    fun photoInViewerStaysPng() {
        val result = features { x, y -> if (y in 800..1520) noise(x, y) else 0xFF000000.toInt() }
        assertTrue(result.photoArea in 0.25F..0.35F)
        assertEquals(AutoChoice.PNG, AutoFormat.choose(result))
    }

    @Test
    fun mostlyPhotoIsWebp() {
        val result = features { x, y -> if (y < 1800) noise(x, y) else 0xFFFFFFFF.toInt() }
        assertEquals(AutoChoice.WEBP_LOSSLESS, AutoFormat.choose(result))
    }

    @Test
    fun colorCountStopsAtCap() {
        assertEquals(AutoFormat.COLOR_CAP, features(::noise).colors)
    }

    @Test
    fun tinyImagesDoNotFail() {
        val result = AutoFormat.features(1, 1) { _, out -> out[0] = 0 }
        assertEquals(AutoChoice.PNG, AutoFormat.choose(result))
    }
}
