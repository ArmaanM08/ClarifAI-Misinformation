import {NativeModules, NativeEventEmitter, Platform} from 'react-native';

const {OverlayModule: NativeOverlayModule} = NativeModules as any;

const nativeModule = NativeOverlayModule || null;

const emitter = nativeModule ? new NativeEventEmitter(nativeModule) : null;

const startOverlay = async () => {
  if (!nativeModule) throw new Error('Native OverlayModule not found');
  if (Platform.OS === 'android') {
    return nativeModule.startOverlay();
  }
  return Promise.resolve();
};

const stopOverlay = async () => {
  if (!nativeModule) return;
  if (Platform.OS === 'android') {
    return nativeModule.stopOverlay();
  }
};

export default {
  nativeModule,
  emitter,
  startOverlay,
  stopOverlay,
};
