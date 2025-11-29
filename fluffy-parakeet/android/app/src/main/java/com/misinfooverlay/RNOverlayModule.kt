package com.misinfooverlay

import android.content.Intent
import android.net.Uri
import android.os.Build
import android.provider.Settings
import com.facebook.react.bridge.Arguments
import com.facebook.react.bridge.Promise
import com.facebook.react.bridge.ReactApplicationContext
import com.facebook.react.bridge.ReactContextBaseJavaModule
import com.facebook.react.bridge.ReactMethod
import com.facebook.react.modules.core.DeviceEventManagerModule
import java.util.concurrent.CopyOnWriteArrayList

class RNOverlayModule(private val reactContext: ReactApplicationContext) :
    ReactContextBaseJavaModule(reactContext) {

    private val captureManager = ScreenCaptureManager.getInstance(reactContext)
    private val overlayListener: (OverlayCaptureEvent) -> Unit = { event ->
        emitToJs(event)
    }

    override fun getName(): String = "RNOverlayModule"

    override fun initialize() {
        super.initialize()
        OverlayEventEmitter.register(overlayListener)
    }

    override fun onCatalystInstanceDestroy() {
        OverlayEventEmitter.unregister(overlayListener)
        super.onCatalystInstanceDestroy()
    }

    @ReactMethod
    fun startOverlay(promise: Promise) {
        val appContext = reactContext.applicationContext
        if (!canDrawOverlays()) {
            launchOverlaySettings()
            promise.reject("overlay_permission", reactContext.getString(R.string.overlay_permission_required))
            return
        }
        try {
            OverlayService.start(appContext)
            promise.resolve(null)
        } catch (t: Throwable) {
            promise.reject("overlay_start_failed", t)
        }
    }

    @ReactMethod
    fun stopOverlay(promise: Promise) {
        try {
            OverlayService.stop(reactContext.applicationContext)
            promise.resolve(null)
        } catch (t: Throwable) {
            promise.reject("overlay_stop_failed", t)
        }
    }

    @ReactMethod
    fun captureOnce(promise: Promise) {
        captureManager.captureOnce(onSuccess = { result ->
            OverlayEventEmitter.emit(
                OverlayCaptureEvent(
                    base64 = result.base64,
                    width = result.width,
                    height = result.height,
                    ocrText = result.ocrText,
                    error = null
                )
            )
            promise.resolve(result.base64)
        }, onFailure = { error ->
            OverlayEventEmitter.emit(
                OverlayCaptureEvent(
                    base64 = null,
                    width = 0,
                    height = 0,
                    ocrText = null,
                    error = error.localizedMessage ?: "capture_failed"
                )
            )
            promise.reject("capture_failed", error)
        })
    }

    private fun emitToJs(event: OverlayCaptureEvent) {
        val params = Arguments.createMap().apply {
            putString("base64", event.base64)
            putInt("width", event.width)
            putInt("height", event.height)
            if (event.ocrText != null) {
                putString("ocr_text_opt", event.ocrText)
            } else {
                putNull("ocr_text_opt")
            }
            if (event.error != null) {
                putString("error", event.error)
            } else {
                putNull("error")
            }
        }
        reactContext
            .getJSModule(DeviceEventManagerModule.RCTDeviceEventEmitter::class.java)
            .emit(EVENT_NAME, params)
    }

    private fun canDrawOverlays(): Boolean {
        return Build.VERSION.SDK_INT < Build.VERSION_CODES.M || Settings.canDrawOverlays(reactContext)
    }

    private fun launchOverlaySettings() {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.M) return
        val intent = Intent(
            Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
            Uri.parse("package:${reactContext.packageName}")
        ).apply {
            addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        }
        reactContext.startActivity(intent)
    }

    companion object {
        private const val EVENT_NAME = "Overlay.CaptureResult"
    }
}

/** Lightweight event bus so the foreground service can talk to RN without holding a ReactContext */
data class OverlayCaptureEvent(
    val base64: String?,
    val width: Int,
    val height: Int,
    val ocrText: String?,
    val error: String?
)

object OverlayEventEmitter {
    private val listeners = CopyOnWriteArrayList<(OverlayCaptureEvent) -> Unit>()

    fun register(listener: (OverlayCaptureEvent) -> Unit) {
        listeners.add(listener)
    }

    fun unregister(listener: (OverlayCaptureEvent) -> Unit) {
        listeners.remove(listener)
    }

    fun emit(event: OverlayCaptureEvent) {
        listeners.forEach { it.invoke(event) }
    }
}
