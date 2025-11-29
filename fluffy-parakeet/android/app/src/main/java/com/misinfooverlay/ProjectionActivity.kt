package com.misinfooverlay

import android.app.Activity
import android.content.Intent
import android.os.Bundle

/**
 * Transparent trampoline activity that requests the MediaProjection consent dialog.
 */
class ProjectionActivity : Activity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val manager = ScreenCaptureManager.getInstance(applicationContext)
        if (manager.hasProjection()) {
            finish()
            return
        }
        if (savedInstanceState == null) {
            val intent = manager.createScreenCaptureIntent()
            startActivityForResult(intent, REQUEST_CODE)
        }
    }

    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        if (requestCode == REQUEST_CODE) {
            ScreenCaptureManager.getInstance(applicationContext).handleProjectionResult(resultCode, data)
            finish()
        }
    }

    companion object {
        private const val REQUEST_CODE = 5481
    }
}
