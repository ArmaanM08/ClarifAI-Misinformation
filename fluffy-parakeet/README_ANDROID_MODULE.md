# React Native MediaProjection Overlay Module

Native Android module that exposes a persistent "Game Mode" style floating overlay button and one-tap screen capture APIs to React Native. The overlay sits above any app via `TYPE_APPLICATION_OVERLAY`, keeps a foreground notification visible, and captures a single frame using the `MediaProjection` stack. Results are surfaced to JS through Promises and a `NativeEventEmitter` channel.

## Features
- Foreground `OverlayService` hosting a draggable overlay button with long-press shortcuts.
- Seamless MediaProjection consent hop through `ProjectionActivity`, cached for the session.
- Single-frame capture via `ScreenCaptureManager` (MediaProjection + VirtualDisplay + ImageReader) with PNG + Base64 payloads.
- React Native bridge exposing `startOverlay()`, `stopOverlay()`, and `captureOnce()` plus the `Overlay.CaptureResult` event.
- Extensible OCR hook (ML Kit/Tessaract ready) returning optional `ocr_text_opt` in the payload.

## Android integration steps
1. **Drop sources** into `android/app/src/main/java/com/misinfooverlay` (or adjust the namespace to your org).
2. **Wire Gradle**: merge `android/build.gradle` contents into your app module (`android/app/build.gradle`). Ensure:
   ```groovy
   plugins {
     id 'org.jetbrains.kotlin.android'
   }

   android {
     compileSdk 34
     defaultConfig { minSdk 24 }
     kotlinOptions { jvmTarget = '17' }
   }

   dependencies {
     implementation 'androidx.core:core-ktx:1.13.1'
     implementation 'androidx.appcompat:appcompat:1.7.0'
     implementation 'com.google.android.material:material:1.12.0'
   }
   ```
3. **Manifest**: copy the provided `AndroidManifest.xml` entries (permissions, `OverlayService`, `ProjectionActivity`). Note the use of `foregroundServiceType="mediaProjection"`.
4. **Autolinking**: RN 0.60+ picks up `RNOverlayPackage` automatically. For older apps, add in `MainApplication#packages`:
   ```kotlin
   override fun getPackages(): List<ReactPackage> = listOf(
       MainReactPackage(),
       RNOverlayPackage()
   )
   ```
5. **Request permissions** in JS before starting the overlay:
   - `SYSTEM_ALERT_WINDOW`: open `ACTION_MANAGE_OVERLAY_PERMISSION`.
   - `POST_NOTIFICATIONS` (Android 13+) so the foreground notification can appear.
   - `FOREGROUND_SERVICE` + `FOREGROUND_SERVICE_MEDIA_PROJECTION` live in the manifest, but explain the usage in your in-app copy.
6. **Privacy UX**: show a disclosure before the MediaProjection consent dialog so users know what will be captured and why.

## React Native wrapper usage
See `src/native/OverlayModule.js` for the helper already wired to `NativeEventEmitter`.

```javascript
import OverlayModule, { EVENTS } from './src/native/OverlayModule';

useEffect(() => {
  const sub = OverlayModule.addListener(payload => {
    if (payload.error) {
      console.warn('Capture failed', payload.error);
      return;
    }
    console.log('Frame size', payload.width, payload.height);
  });
  return () => sub.remove();
}, []);

await OverlayModule.startOverlay();
const base64Png = await OverlayModule.captureOnce();
```

## Testing checklist
- ✅ Toggle overlay permission and ensure `startOverlay()` surfaces the guidance toast + settings intent.
- ✅ Accept MediaProjection consent once and capture multiple frames without re-prompting while the service runs.
- ✅ Kill the app process; the overlay persists until `stopOverlay()` is called.
- ✅ Verify notification channel text, title, and icon meet Play policies.
- ✅ Confirm `Overlay.CaptureResult` fires for both JS-invoked captures and overlay button taps.

## Play Store compliance notes
- Declare *screen capture* and *overlay* capabilities in the Data Safety form plus any exposed user data in the capture payload.
- Foreground services must show a non-dismissable notification that clearly states why the service is active (sample strings included).
- Because screenshots may contain personal data, document retention/deletion rules in your privacy policy and consider gating OCR under an explicit opt-in.
- MediaProjection consent UI is handled by Android; however you still need an in-app disclosure before launching it and controls for turning off the overlay quickly (long-press opens OS settings by default).

## Troubleshooting
- **`overlay_permission` rejection**: ensure the React Native side waits for `ACTION_MANAGE_OVERLAY_PERMISSION` before retrying `startOverlay()`.
- **Timeouts**: captures fallback after 2 seconds. Look for `Timed out waiting for frame` in JS to prompt the user to relaunch.
- **OEM exclusions**: certain OEMs disable `TYPE_APPLICATION_OVERLAY` for background-started services. Prompt users to add the app to battery/overlay allowlists where applicable.
