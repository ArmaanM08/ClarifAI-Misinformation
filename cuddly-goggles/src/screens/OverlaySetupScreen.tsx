import React from 'react';
import {View} from 'react-native';
import {Button, Text} from 'react-native-paper';
import OverlayModule from '../native/OverlayModule';

const OverlaySetupScreen = () => {
  const handleStart = async () => {
    try {
      await OverlayModule.startOverlay();
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <View style={{flex:1, padding:16}}>
      <Text variant="labelLarge">Enable overlay permission in Android settings.</Text>
      <Button mode="contained" onPress={handleStart} style={{marginTop:16}}>Start Overlay</Button>
      <Button onPress={() => OverlayModule.stopOverlay()} style={{marginTop:8}}>Stop Overlay</Button>
    </View>
  );
};

export default OverlaySetupScreen;
