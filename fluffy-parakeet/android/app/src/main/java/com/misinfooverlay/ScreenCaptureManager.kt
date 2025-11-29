package com.misinfooverlay

import android.app.Activity
import android.content.Context
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.Matrix
import android.graphics.PixelFormat
import android.hardware.display.DisplayManager
import android.hardware.display.VirtualDisplay
import android.media.Image
import android.media.ImageReader
import android.media.projection.MediaProjection
import android.media.projection.MediaProjectionManager
import android.os.Handler
import android.os.HandlerThread
import android.util.Base64
import android.view.Surface
import android.view.WindowManager
import java.io.ByteArrayOutputStream
import java.util.concurrent.CopyOnWriteArrayList
import java.util.concurrent.TimeoutException
import java.util.concurrent.atomic.AtomicBoolean

/**
 * Handles MediaProjection lifecycle and single-shot frame captures.
 */
class ScreenCaptureManager private constructor(private val context: Context) {

    data class CaptureResult(
        val base64: String,
        val width: Int,
        val height: Int,
        val ocrText: String? = null
    )

    private data class ProjectionCallback(
        val onSuccess: () -> Unit,
        val onError: (Throwable) -> Unit
    )

    private val projectionManager =
        context.getSystemService(Context.MEDIA_PROJECTION_SERVICE) as MediaProjectionManager
    private val windowManager =
        context.getSystemService(Context.WINDOW_SERVICE) as WindowManager

    private val handlerThread = HandlerThread("ScreenCaptureThread").apply { start() }
    private val handler = Handler(handlerThread.looper)
    private val permissionCallbacks = CopyOnWriteArrayList<ProjectionCallback>()
    private val captureInFlight = AtomicBoolean(false)

    @Volatile
    private var requestingPermission = false

    @Volatile
    private var mediaProjection: MediaProjection? = null
    private var projectionCallback: MediaProjection.Callback? = null
    private var virtualDisplay: VirtualDisplay? = null
    private var imageReader: ImageReader? = null
    private var timeoutRunnable: Runnable? = null

    fun hasProjection(): Boolean = mediaProjection != null

    fun createScreenCaptureIntent(): Intent = projectionManager.createScreenCaptureIntent()

    fun ensureProjection(onReady: () -> Unit, onFailure: (Throwable) -> Unit) {
        if (mediaProjection != null) {
            onReady()
            return
        }
        permissionCallbacks.add(ProjectionCallback(onReady, onFailure))
        if (!requestingPermission) {
            requestingPermission = true
            val intent = Intent(context, ProjectionActivity::class.java).apply {
                addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            }
            context.startActivity(intent)
        }
    }

    fun captureOnce(
        onSuccess: (CaptureResult) -> Unit,
        onFailure: (Throwable) -> Unit
    ) {
        ensureProjection(onReady = {
            if (!captureInFlight.compareAndSet(false, true)) {
                onFailure(IllegalStateException("Capture already running"))
                return@ensureProjection
            }
            handler.post { startCapture(onSuccess, onFailure) }
        }, onFailure = onFailure)
    }

    internal fun handleProjectionResult(resultCode: Int, data: Intent?) {
        requestingPermission = false
        if (resultCode == Activity.RESULT_OK && data != null) {
            val callback = object : MediaProjection.Callback() {
                override fun onStop() {
                    cleanupProjection()
                }
            }
            projectionCallback = callback
            mediaProjection = projectionManager.getMediaProjection(resultCode, data).apply {
                registerCallback(callback, handler)
            }
            flushProjectionCallbacks(success = true)
        } else {
            flushProjectionCallbacks(success = false, error = IllegalStateException("MediaProjection consent denied"))
        }
    }

    private fun flushProjectionCallbacks(success: Boolean, error: Throwable? = null) {
        val callbacks = permissionCallbacks.toList()
        permissionCallbacks.clear()
        callbacks.forEach { callback ->
            if (success) callback.onSuccess() else callback.onError(error ?: RuntimeException("Unknown error"))
        }
    }

    private fun startCapture(
        onSuccess: (CaptureResult) -> Unit,
        onFailure: (Throwable) -> Unit
    ) {
        try {
            val displayMetrics = context.resources.displayMetrics
            val width = displayMetrics.widthPixels
            val height = displayMetrics.heightPixels
            val density = displayMetrics.densityDpi

            releaseVirtualDisplay()
            val reader = ImageReader.newInstance(width, height, PixelFormat.RGBA_8888, 2)
            imageReader = reader

            reader.setOnImageAvailableListener({ availableReader ->
                var image: Image? = null
                try {
                    image = availableReader.acquireLatestImage()
                    if (image == null) {
                        return@setOnImageAvailableListener
                    }
                    reader.setOnImageAvailableListener(null, handler)
                    cancelTimeout()
                    val captureResult = convertImageToResult(image)
                    onSuccess(captureResult)
                } catch (t: Throwable) {
                    onFailure(t)
                } finally {
                    image?.close()
                    captureInFlight.set(false)
                    releaseVirtualDisplay()
                }
            }, handler)

            mediaProjection?.let {
                virtualDisplay = it.createVirtualDisplay(
                    "MisinfoOverlayCapture",
                    width,
                    height,
                    density,
                    DisplayManager.VIRTUAL_DISPLAY_FLAG_AUTO_MIRROR,
                    reader.surface,
                    null,
                    handler
                )
            } ?: throw IllegalStateException("MediaProjection is null")

            timeoutRunnable = Runnable {
                if (captureInFlight.getAndSet(false)) {
                    releaseVirtualDisplay()
                    onFailure(TimeoutException("Timed out waiting for frame"))
                }
            }.also { handler.postDelayed(it, 2000) }
        } catch (t: Throwable) {
            captureInFlight.set(false)
            onFailure(t)
        }
    }

    private fun convertImageToResult(image: Image): CaptureResult {
        val plane = image.planes.first()
        val buffer = plane.buffer
        val pixelStride = plane.pixelStride
        val rowStride = plane.rowStride
        val width = image.width
        val height = image.height
        val rowPadding = rowStride - pixelStride * width
        val bitmapWidth = width + rowPadding / pixelStride

        val tempBitmap = Bitmap.createBitmap(bitmapWidth, height, Bitmap.Config.ARGB_8888)
        buffer.rewind()
        tempBitmap.copyPixelsFromBuffer(buffer)
        val cropped = Bitmap.createBitmap(tempBitmap, 0, 0, width, height)
        if (!tempBitmap.isRecycled) {
            tempBitmap.recycle()
        }

        val rotated = applyRotationIfNeeded(cropped)
        val byteStream = ByteArrayOutputStream()
        rotated.compress(Bitmap.CompressFormat.PNG, 100, byteStream)
        val base64 = Base64.encodeToString(byteStream.toByteArray(), Base64.NO_WRAP)
        val ocrText = runOnDeviceOcr(rotated)
        return CaptureResult(
            base64 = base64,
            width = rotated.width,
            height = rotated.height,
            ocrText = ocrText
        )
    }

    private fun applyRotationIfNeeded(bitmap: Bitmap): Bitmap {
        @Suppress("DEPRECATION")
        val rotation = windowManager.defaultDisplay.rotation
        val degrees = when (rotation) {
            Surface.ROTATION_90 -> -90f
            Surface.ROTATION_180 -> 180f
            Surface.ROTATION_270 -> 90f
            else -> 0f
        }
        if (degrees == 0f) return bitmap
        val matrix = Matrix().apply { postRotate(degrees) }
        return Bitmap.createBitmap(bitmap, 0, 0, bitmap.width, bitmap.height, matrix, true).also {
            bitmap.recycle()
        }
    }

    private fun runOnDeviceOcr(bitmap: Bitmap): String? {
        // Placeholder for integrating ML Kit / on-device OCR.
        // Keeping the hook allows teams to plug in their preferred stack later on.
        return null
    }

    private fun releaseVirtualDisplay() {
        cancelTimeout()
        imageReader?.setOnImageAvailableListener(null, handler)
        imageReader?.close()
        imageReader = null
        virtualDisplay?.release()
        virtualDisplay = null
    }

    private fun cleanupProjection() {
        releaseVirtualDisplay()
        captureInFlight.set(false)
        projectionCallback?.let { callback ->
            try {
                mediaProjection?.unregisterCallback(callback)
            } catch (_: Throwable) {
            }
        }
        projectionCallback = null
        try {
            mediaProjection?.stop()
        } catch (_: Throwable) {
        }
        mediaProjection = null
    }

    private fun cancelTimeout() {
        timeoutRunnable?.let { handler.removeCallbacks(it) }
        timeoutRunnable = null
    }

    companion object {
        @Volatile
        private var instance: ScreenCaptureManager? = null

        fun getInstance(context: Context): ScreenCaptureManager {
            return instance ?: synchronized(this) {
                instance ?: ScreenCaptureManager(context.applicationContext).also { instance = it }
            }
        }
    }
}
