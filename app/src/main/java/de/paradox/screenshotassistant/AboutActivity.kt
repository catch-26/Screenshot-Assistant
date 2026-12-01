package de.paradox.screenshotassistant

import android.content.Intent
import android.net.Uri
import android.os.Bundle
import android.view.ViewGroup
import androidx.annotation.DrawableRes
import androidx.appcompat.app.AppCompatActivity
import de.paradox.screenshotassistant.databinding.ActivityAboutBinding
import de.paradox.screenshotassistant.databinding.ItemLinkBinding
import de.paradox.screenshotassistant.util.installSoftRipples

class AboutActivity : AppCompatActivity() {
    private lateinit var v: ActivityAboutBinding

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        v = ActivityAboutBinding.inflate(layoutInflater)
        setContentView(v.root)
        installSoftRipples(v.root)

        v.header.showAppVersion()

        v.projectList.addLink(R.drawable.ic_github_gray_24dp, getString(R.string.about_source), "catch-26/Screenshot-Assistant", REPO_URL)
        v.projectList.addLink(R.drawable.ic_info_outline_gray_24dp, getString(R.string.about_releases), getString(R.string.about_releases_subtitle), "$REPO_URL/releases")
        v.projectList.addLink(R.drawable.ic_grade_unfocused_24dp, getString(R.string.about_original), "beatbrot/ScreenshotAssistant", "https://github.com/beatbrot/ScreenshotAssistant")
        v.projectList.addLink(R.drawable.ic_book_gray_24dp, getString(R.string.license), getString(R.string.apache_2), "$REPO_URL/blob/master/LICENSE")

        for (library in libraries) {
            v.libraryList.addLink(R.drawable.ic_book_gray_24dp, library.name, library.version, library.url)
        }
    }

    private fun ViewGroup.addLink(@DrawableRes icon: Int, title: String, subtitle: String, url: String) {
        val item = ItemLinkBinding.inflate(layoutInflater, this, true)
        item.icon.setImageResource(icon)
        item.title.text = title
        item.subtitle.text = subtitle
        item.root.setOnClickListener { startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url))) }
    }

    private companion object {
        const val REPO_URL = "https://github.com/catch-26/Screenshot-Assistant"
    }

    private class Library(val name: String, val version: String, val url: String)

    private val libraries = listOf(
        Library("Android Image Cropper", "4.7.0", "https://github.com/CanHub/Android-Image-Cropper"),
        Library("AndroidX, Material Components", "Jetpack", "https://developer.android.com/jetpack/androidx"),
    )
}
