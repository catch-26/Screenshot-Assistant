package de.paradox.screenshotassistant.voice

import android.service.voice.VoiceInteractionService
import de.paradox.screenshotassistant.setup.cancelAssistantNotification
import de.paradox.screenshotassistant.setup.isDefaultAssistant
import de.paradox.screenshotassistant.setup.wasAssistant
import de.paradox.screenshotassistant.util.logEvent

// Direct boot aware, so Android binds it at system start and does not depend on a second bind after unlock.
class InteractionService : VoiceInteractionService() {
    override fun onCreate() {
        super.onCreate()
        logEvent("InteractionService created")
    }

    override fun onReady() {
        super.onReady()
        logEvent("InteractionService ready")
        isRunning = true
        wasAssistant = true
        cancelAssistantNotification()
    }

    override fun onShutdown() {
        logEvent("InteractionService shut down")
        isRunning = false
        // Android shuts the service down when the user picks another assistant.
        wasAssistant = isDefaultAssistant
        super.onShutdown()
    }

    override fun onDestroy() {
        logEvent("InteractionService destroyed")
        isRunning = false
        super.onDestroy()
    }

    companion object {
        @Volatile
        var isRunning = false
            private set
    }
}
