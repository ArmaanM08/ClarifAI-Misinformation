import React from 'react';
import {View} from 'react-native';
import {Button, Text} from 'react-native-paper';

const HomeScreen = ({navigation}:any) => {
  return (
    <View style={{flex:1, justifyContent:'center', alignItems:'center'}}>
      <Text variant="headlineMedium">Overlay Analysis</Text>
      <Button mode="contained" onPress={() => navigation.navigate('OverlaySetup')} style={{marginTop:16}}>
        Setup Overlay
      </Button>
      <Button onPress={() => navigation.navigate('History')} style={{marginTop:16}}>
        View History
      </Button>
    </View>
  );
};

export default HomeScreen;
