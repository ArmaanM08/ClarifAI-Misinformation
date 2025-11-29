import React, {useEffect, useRef} from 'react';
import {Provider as PaperProvider} from 'react-native-paper';
import {NavigationContainer} from '@react-navigation/native';
import {navigationRef} from './navigation';
import {RootStack} from './navigation';
import {theme} from './theme/theme';
import OverlayModule from './native/OverlayModule';
import {NativeEventEmitter} from 'react-native';
import {useAnalysisStore} from './store/useAnalysisStore';

const App = () => {
  const setIncoming = useAnalysisStore(s => s.setIncomingCapture);
  const emitterRef = useRef<NativeEventEmitter | null>(null);

  useEffect(() => {
    // Subscribe to native overlay capture events
    const emitter = new NativeEventEmitter(OverlayModule.nativeModule || {});
    emitterRef.current = emitter;
    const sub = emitter.addListener('OverlayCaptureEvent', (event: any) => {
      // event should include base64 screenshot and metadata
      setIncoming(event);
      // route to progress screen
      navigationRef.current?.navigate('AnalysisProgress', {capture: event});
    });

    return () => {
      sub.remove();
    };
  }, [setIncoming]);

  return (
    <PaperProvider theme={theme}>
      <NavigationContainer ref={navigationRef}>
        <RootStack />
      </NavigationContainer>
    </PaperProvider>
  );
};

export default App;
