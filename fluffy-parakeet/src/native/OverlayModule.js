import { NativeEventEmitter, NativeModules, Platform } from 'react-native';

const { RNOverlayModule } = NativeModules;

if (!RNOverlayModule) {
  throw new Error('RNOverlayModule is not linked. Did you run pod install / gradlew assemble?');
}

const emitter = new NativeEventEmitter(RNOverlayModule);
const EVENT = 'Overlay.CaptureResult';

const OverlayModule = {
  EVENTS: {
    CAPTURE_RESULT: EVENT,
  },
  startOverlay: () => RNOverlayModule.startOverlay(),
  stopOverlay: () => RNOverlayModule.stopOverlay(),
  captureOnce: () => RNOverlayModule.captureOnce(),
  addListener: (listener) => emitter.addListener(EVENT, listener),
  removeAllListeners: () => emitter.removeAllListeners(EVENT),
};

export function ensureOverlayPermission() {
  if (Platform.OS !== 'android') {
    return Promise.resolve(true);
  }
  return RNOverlayModule.startOverlay()
    .then(() => true)
    .catch((err) => {
      if (err?.code === 'overlay_permission') {
        // JS caller can open ACTION_MANAGE_OVERLAY_PERMISSION and retry later.
        return false;
      }
      throw err;
    });
}

export default OverlayModule;
