package de.paradox.screenshotassistant.editor

import android.app.Application
import android.graphics.Bitmap
import android.graphics.Rect
import android.net.Uri
import androidx.annotation.MainThread
import androidx.annotation.WorkerThread
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.LiveData
import androidx.lifecycle.MutableLiveData
import androidx.lifecycle.viewModelScope
import de.paradox.screenshotassistant.editor.draw.DrawStack
import de.paradox.screenshotassistant.image.AutoFormat
import de.paradox.screenshotassistant.image.Encoding
import de.paradox.screenshotassistant.image.ImageFormat
import de.paradox.screenshotassistant.image.SaveResult
import de.paradox.screenshotassistant.image.imageFormat
import de.paradox.screenshotassistant.image.saveImage
import de.paradox.screenshotassistant.image.setSaveFolder
import de.paradox.screenshotassistant.util.sharedPrefs
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

class EditorViewModel(application: Application) : AndroidViewModel(application) {

    private val context: Application
        get() = getApplication()

    private val _saveEvent = MutableLiveData<SaveEvent?>()
    val saveEvent: LiveData<SaveEvent?>
        get() = _saveEvent

    private var lastSaved: SavedImage? = null
    private var lastSavedFolder = ""

    private var saving = false

    // The edited image waiting for the folder picker, so it survives leaving the editor for the picker.
    private var pendingSave: Bitmap? = null

    // Starts from the start-screen defaults; a change in the editor only applies to this screenshot.
    val format = MutableLiveData(context.sharedPrefs.imageFormat)

    // What Auto picked for the image shown last; null until the first check finishes.
    val autoEncoding = MutableLiveData<Encoding?>(null)

    val formatDrawerOpen = MutableLiveData(false)

    val editingMode = MutableLiveData(EditingMode.CROP)

    // The full screenshot stays untouched; edits and crop are only combined on Save or Share.
    var screenshot: Bitmap? = null

    var drawStack = DrawStack()

    // Null means the whole screenshot.
    var cropRect: Rect? = null

    val imageFormat: ImageFormat
        get() = checkNotNull(format.value)

    // The screenshot is checked once on opening, so the chip shows Auto's pick before Save.
    @MainThread
    fun checkAutoFormat(image: Bitmap) {
        if (autoEncoding.value != null) return
        viewModelScope.launch {
            autoEncoding.value = withContext(Dispatchers.Default) { AutoFormat.choose(image) }
        }
    }

    // Auto decides again on the final crop and drawing, which can differ from the full screenshot.
    @WorkerThread
    private fun encodingFor(image: Bitmap, format: ImageFormat): Encoding =
        format.encodingFor(image).also { if (format == ImageFormat.AUTO) autoEncoding.postValue(it) }

    @MainThread
    fun shareEncoding(image: Bitmap): Encoding = imageFormat.encodingFor(image).also {
        if (imageFormat == ImageFormat.AUTO) autoEncoding.value = it
    }

    // Pressing Save again only writes a new file if the image or format changed since the last save.
    @MainThread
    fun saveImage(image: Bitmap) {
        if (saving) {
            _saveEvent.value = SaveEvent.StillSaving
            return
        }
        val format = imageFormat
        val previous = lastSaved
        val previousFolder = lastSavedFolder
        saving = true
        viewModelScope.launch {
            val (event, saved) = withContext(Dispatchers.IO) {
                val current = SavedImage(image, encodingFor(image, format))
                val event = if (previous?.matches(current) == true) {
                    SaveEvent.AlreadySaved(previousFolder, current.encoding)
                } else {
                    SaveEvent.Done(context.saveImage(current.image, current.encoding))
                }
                event to current
            }
            saving = false
            val result = (event as? SaveEvent.Done)?.result
            if (result is SaveResult.Saved) {
                lastSaved = saved
                lastSavedFolder = result.folder
            }
            _saveEvent.value = if (result == SaveResult.NoAccess) {
                pendingSave = image
                SaveEvent.ChooseFolder
            } else {
                event
            }
        }
    }

    @MainThread
    fun onSaveFolderPicked(folder: Uri?) {
        val image = pendingSave
        pendingSave = null
        if (folder == null || image == null) {
            _saveEvent.value = SaveEvent.Done(SaveResult.NoAccess)
            return
        }
        context.setSaveFolder(folder)
        saveImage(image)
    }

    fun onSaveEventShown() {
        _saveEvent.value = null
    }
}

sealed interface SaveEvent {
    data class Done(val result: SaveResult) : SaveEvent
    data class AlreadySaved(val folder: String, val encoding: Encoding) : SaveEvent
    data object StillSaving : SaveEvent
    data object ChooseFolder : SaveEvent
}

private class SavedImage(val image: Bitmap, val encoding: Encoding) {
    @WorkerThread
    fun matches(other: SavedImage) = encoding == other.encoding && image.sameAs(other.image)
}
