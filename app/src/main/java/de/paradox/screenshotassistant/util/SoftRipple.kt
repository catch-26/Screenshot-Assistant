package de.paradox.screenshotassistant.util

import android.animation.ValueAnimator
import android.content.res.ColorStateList
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.ColorFilter
import android.graphics.Matrix
import android.graphics.Paint
import android.graphics.PixelFormat
import android.graphics.RadialGradient
import android.graphics.Shader
import android.graphics.drawable.Drawable
import android.graphics.drawable.DrawableWrapper
import android.graphics.drawable.LayerDrawable
import android.graphics.drawable.RippleDrawable
import android.util.TypedValue
import android.view.View
import android.view.ViewGroup
import android.view.animation.PathInterpolator
import com.google.android.material.button.MaterialButton
import com.google.android.material.card.MaterialCardView
import de.paradox.screenshotassistant.R
import kotlin.math.hypot

/**
 * Touch feedback without the grainy Android 12+ ripple: a smooth, soft-edged circle that grows
 * from the touch point, settles over the whole view and fades out quickly on release.
 */
class SoftRippleDrawable(private val view: View, color: Int) : Drawable() {

    private val paint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val shaderMatrix = Matrix()
    private val baseAlpha = Color.alpha(color)
    private var drawableAlpha = 255
    private var pressed = false
    private var startX = 0f
    private var startY = 0f
    private var hotX = Float.NaN
    private var hotY = Float.NaN
    private var grow = 0f
    private var fade = 0f

    private val growAnimator = ValueAnimator.ofFloat(0f, 1f).apply {
        duration = GROW_MS
        interpolator = EASE
        addUpdateListener { grow = it.animatedValue as Float; invalidateSelf() }
    }
    private var fadeAnimator: ValueAnimator? = null

    init {
        val opaque = color or 0xFF000000.toInt()
        paint.shader = RadialGradient(
            0f, 0f, 1f,
            intArrayOf(opaque, opaque, opaque and 0x00FFFFFF),
            floatArrayOf(0f, SOLID_PART, 1f),
            Shader.TileMode.CLAMP,
        )
    }

    override fun draw(canvas: Canvas) {
        if (fade <= 0f) return
        val w = view.width.toFloat()
        val h = view.height.toFloat()
        val maxRadius = hypot(w, h) / 2f / SOLID_PART
        val cx = startX + (w / 2f - startX) * grow
        val cy = startY + (h / 2f - startY) * grow
        val radius = (maxRadius * (START_SCALE + (1f - START_SCALE) * grow)).coerceAtLeast(1f)
        shaderMatrix.setScale(radius, radius)
        shaderMatrix.postTranslate(cx, cy)
        paint.shader.setLocalMatrix(shaderMatrix)
        paint.alpha = (baseAlpha * fade * drawableAlpha / 255f).toInt()
        val save = canvas.save()
        canvas.clipRect(0f, 0f, w, h)
        canvas.drawCircle(cx, cy, radius, paint)
        canvas.restoreToCount(save)
    }

    override fun isStateful() = true

    override fun onStateChange(state: IntArray): Boolean {
        val nowPressed = android.R.attr.state_pressed in state && android.R.attr.state_enabled in state
        if (nowPressed == pressed) return false
        pressed = nowPressed
        if (pressed) enter() else exit()
        return true
    }

    override fun setHotspot(x: Float, y: Float) {
        hotX = x
        hotY = y
    }

    private fun enter() {
        startX = if (hotX.isNaN()) view.width / 2f else hotX
        startY = if (hotY.isNaN()) view.height / 2f else hotY
        growAnimator.cancel()
        grow = 0f
        growAnimator.start()
        animateFade(1f, FADE_IN_MS)
    }

    private fun exit() {
        animateFade(0f, FADE_OUT_MS)
    }

    private fun animateFade(target: Float, ms: Long) {
        fadeAnimator?.cancel()
        fadeAnimator = ValueAnimator.ofFloat(fade, target).apply {
            duration = ms
            interpolator = EASE
            addUpdateListener { fade = it.animatedValue as Float; invalidateSelf() }
            start()
        }
    }

    override fun jumpToCurrentState() {
        growAnimator.cancel()
        fadeAnimator?.cancel()
        grow = 1f
        fade = if (pressed) 1f else 0f
        invalidateSelf()
    }

    override fun setVisible(visible: Boolean, restart: Boolean): Boolean {
        if (!visible) jumpToCurrentState()
        return super.setVisible(visible, restart)
    }

    override fun setAlpha(alpha: Int) {
        drawableAlpha = alpha
        invalidateSelf()
    }

    override fun getAlpha() = drawableAlpha

    override fun setColorFilter(colorFilter: ColorFilter?) {
        paint.colorFilter = colorFilter
        invalidateSelf()
    }

    @Deprecated("Deprecated in Java")
    override fun getOpacity() = PixelFormat.TRANSLUCENT

    private companion object {
        const val GROW_MS = 260L
        const val FADE_IN_MS = 70L
        const val FADE_OUT_MS = 240L
        const val SOLID_PART = 0.7f
        const val START_SCALE = 0.15f
        val EASE = PathInterpolator(0.2f, 0f, 0f, 1f)
    }
}

/** Replaces the platform ripple of this view with [SoftRippleDrawable]. */
fun View.softRipple(color: Int = defaultRippleColor()) {
    setTag(R.id.soft_ripple, true)
    val soft = SoftRippleDrawable(this, color)
    if (this is MaterialButton) {
        rippleColor = TRANSPARENT
        silenceRipple(background)
    } else {
        background = withoutRipple(background)
    }
    val oldForeground = foreground
    foreground = when {
        oldForeground == null || hasRipple(oldForeground) -> soft
        else -> LayerDrawable(arrayOf(oldForeground, soft))
    }
    clipToOutline = true
}

/** Swaps every platform ripple below [root] for a soft one, also for views added later. */
fun installSoftRipples(root: View) {
    applySoftRipples(root)
    root.viewTreeObserver.addOnGlobalLayoutListener { applySoftRipples(root) }
}

private fun applySoftRipples(view: View) {
    if (view is MaterialCardView) {
        if (view.isClickable) {
            view.rippleColor = TRANSPARENT
            silenceRipple(view.foreground)
        }
    } else if (view.getTag(R.id.soft_ripple) == null && view.isClickable &&
        (view is MaterialButton || hasRipple(view.background) || hasRipple(view.foreground))
    ) {
        view.softRipple()
    }
    if (view is ViewGroup) {
        for (i in 0 until view.childCount) applySoftRipples(view.getChildAt(i))
    }
}

private fun View.defaultRippleColor(): Int {
    if (this is MaterialButton) {
        rippleColor?.let { colors ->
            val pressed = intArrayOf(android.R.attr.state_pressed, android.R.attr.state_enabled)
            return colors.getColorForState(pressed, colors.defaultColor)
        }
    }
    val value = TypedValue()
    context.theme.resolveAttribute(androidx.appcompat.R.attr.colorControlHighlight, value, true)
    return if (value.resourceId != 0) context.getColor(value.resourceId) else value.data
}

private val TRANSPARENT = ColorStateList.valueOf(Color.TRANSPARENT)

private fun silenceRipple(drawable: Drawable?) {
    when (drawable) {
        is RippleDrawable -> {
            drawable.setColor(TRANSPARENT)
            drawable.effectColor = TRANSPARENT
        }
        is DrawableWrapper -> silenceRipple(drawable.drawable)
        is LayerDrawable -> for (i in 0 until drawable.numberOfLayers) silenceRipple(drawable.getDrawable(i))
    }
}

private fun hasRipple(drawable: Drawable?): Boolean = when (drawable) {
    is RippleDrawable -> true
    is DrawableWrapper -> hasRipple(drawable.drawable)
    else -> false
}

private fun withoutRipple(drawable: Drawable?): Drawable? = when (drawable) {
    is RippleDrawable -> {
        val layers = (0 until drawable.numberOfLayers)
            .filter { drawable.getId(it) != android.R.id.mask }
            .map { drawable.getDrawable(it) }
        when (layers.size) {
            0 -> null
            1 -> layers[0]
            else -> LayerDrawable(layers.toTypedArray())
        }
    }
    is DrawableWrapper -> drawable.apply { this.drawable = withoutRipple(this.drawable) }
    else -> drawable
}
