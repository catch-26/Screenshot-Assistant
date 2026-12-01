package de.paradox.screenshotassistant.image

import android.content.SharedPreferences
import android.graphics.Bitmap
import java.io.OutputStream
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

// The format the user picks. Entry names are stored in the preferences, so renaming one resets that choice.
enum class ImageFormat(val label: String, val fixed: Encoding?) {
    AUTO("AUTO", null),
    JPEG("JPG", Encoding.JPEG),
    PNG("PNG", Encoding.PNG),
    WEBP("WEBP", Encoding.WEBP_LOSSLESS);

    fun encodingFor(image: Bitmap): Encoding = fixed ?: AutoFormat.choose(image)
}

// How a file is actually written. Manual WEBP was the deprecated WEBP at 100, which Android writes as lossless at effort 75.
enum class Encoding(
    val label: String,
    val detail: String?,
    private val compressFormat: Bitmap.CompressFormat,
    val quality: Int,
    private val extension: String,
    val mimeType: String
) {
    JPEG("JPG", null, Bitmap.CompressFormat.JPEG, 100, "jpg", "image/jpeg"),
    PNG("PNG", null, Bitmap.CompressFormat.PNG, 100, "png", "image/png"),
    WEBP_LOSSLESS("WEBP", "lossless", Bitmap.CompressFormat.WEBP_LOSSLESS, 75, "webp", "image/webp"),
    WEBP_LOSSY("WEBP", "lossy", Bitmap.CompressFormat.WEBP_LOSSY, 95, "webp", "image/webp");

    val fullLabel: String
        get() = listOfNotNull(label, detail).joinToString(" ")

    fun encode(image: Bitmap, stream: OutputStream): Boolean = image.compress(compressFormat, quality, stream)

    fun newFileName(): String =
        "Screenshot-${SimpleDateFormat("yyyy-MM-dd'-'HH-mm-ss", Locale.US).format(Date())}.$extension"
}

private const val FORMAT_KEY = "image_format"

var SharedPreferences.imageFormat: ImageFormat
    get() = getString(FORMAT_KEY, null).let { stored -> ImageFormat.entries.firstOrNull { it.name == stored } } ?: ImageFormat.AUTO
    set(value) = edit().putString(FORMAT_KEY, value.name).apply()
