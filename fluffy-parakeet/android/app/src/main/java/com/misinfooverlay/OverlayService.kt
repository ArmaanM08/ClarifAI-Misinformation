package com.misinfooverlay

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.graphics.PixelFormat
import android.net.Uri
import android.os.Build
import android.os.IBinder
import android.provider.Settings
import android.view.Gravity
import android.view.WindowManager
import android.widget.Toast
import androidx.core.app.NotificationCompat
import androidx.core.content.ContextCompat

/**
 * Foreground service that renders the floating overlay button and triggers captures.
 */
class OverlayService : Service() {

    private lateinit var windowManager: WindowManager
    private var overlayView: FloatingButtonView? = null
    private lateinit var layoutParams: WindowManager.LayoutParams
    private lateinit var captureManager: ScreenCaptureManager

    override fun onCreate() {
        super.onCreate()
        windowManager = getSystemService(Context.WINDOW_SERVICE) as WindowManager
        captureManager = ScreenCaptureManager.getInstance(applicationContext)
        startForeground(NOTIFICATION_ID, buildNotification())
        if (!ensureOverlayPermission()) {
            stopSelf()
            return
        }
        showOverlay()
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        // Service already running; nothing else to do.
        return START_STICKY
    }

    override fun onDestroy() {
        super.onDestroy()
        overlayView?.let {
            try {
                windowManager.removeView(it)
            } catch (_: Throwable) {
            }
        }
        overlayView = null
    }

    override fun onBind(intent: Intent?): IBinder? = null

    private fun showOverlay() {
        if (overlayView != null) return
        val type = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY
        } else {
            @Suppress("DEPRECATION")
            WindowManager.LayoutParams.TYPE_PHONE
        }
        layoutParams = WindowManager.LayoutParams(
            WindowManager.LayoutParams.WRAP_CONTENT,
            WindowManager.LayoutParams.WRAP_CONTENT,
            type,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or
                WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS,
            PixelFormat.TRANSLUCENT
        ).apply {
            gravity = Gravity.TOP or Gravity.START
            x = 80
            y = 320
        }

        val view = FloatingButtonView(this).apply view@{
            callbacks = object : FloatingButtonView.Callbacks {
                override fun onClick() {
                    triggerCapture()
                }

                override fun onLongPress() {
                    openOverlayPermissionSettings()
                }

                override fun onDrag(deltaX: Int, deltaY: Int) {
                    layoutParams.x += deltaX
                    layoutParams.y += deltaY
                    windowManager.updateViewLayout(this@view, layoutParams)
                }
            }
        }
        overlayView = view
        windowManager.addView(view, layoutParams)
    }

    private fun triggerCapture() {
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
        })
    }

    private fun ensureOverlayPermission(): Boolean {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.M) return true
        if (Settings.canDrawOverlays(this)) return true
        Toast.makeText(this, R.string.overlay_permission_required, Toast.LENGTH_LONG).show()
        openOverlayPermissionSettings()
        return false
    }

    private fun openOverlayPermissionSettings() {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.M) return
        val intent = Intent(
            Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
            Uri.parse("package:$packageName")
        ).apply {
            addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        }
        startActivity(intent)
    }

    private fun buildNotification(): Notification {
        val channelId = ensureChannel()
        val launchIntent = packageManager.getLaunchIntentForPackage(packageName)
        val contentIntent = launchIntent ?: Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION).apply {
            data = Uri.parse("package:$packageName")
        }
        val pendingIntent = PendingIntent.getActivity(
            this,
            0,
            contentIntent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
        val text = getString(R.string.notification_body)
        return NotificationCompat.Builder(this, channelId)
            .setSmallIcon(android.R.drawable.ic_menu_camera)
            .setContentTitle(getString(R.string.notification_title))
            .setContentText(text)
            .setContentIntent(pendingIntent)
            .setOngoing(true)
            .build()
    }

    private fun ensureChannel(): String {
        val manager = ContextCompat.getSystemService(this, NotificationManager::class.java) ?: return CHANNEL_ID
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val channel = NotificationChannel(
                CHANNEL_ID,
                getString(R.string.notification_channel_name),
                NotificationManager.IMPORTANCE_MIN
            ).apply {
                description = getString(R.string.notification_channel_description)
                setShowBadge(false)
            }
            manager.createNotificationChannel(channel)
        }
        return CHANNEL_ID
    }

    companion object {
        private const val CHANNEL_ID = "misinfo_overlay_channel"
        private const val NOTIFICATION_ID = 4957

        fun start(context: Context) {
            val intent = Intent(context, OverlayService::class.java)
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                ContextCompat.startForegroundService(context, intent)
            } else {
                context.startService(intent)
            }
        }

        fun stop(context: Context) {
            context.stopService(Intent(context, OverlayService::class.java))
        }
    }
}
