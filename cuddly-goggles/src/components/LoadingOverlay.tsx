import React from 'react';
import {View, ActivityIndicator} from 'react-native';
import {Text} from 'react-native-paper';

const LoadingOverlay = ({message}:{message:string}) => (
  <View style={{position:'absolute',top:0,left:0,right:0,bottom:0,backgroundColor:'rgba(0,0,0,0.4)',justifyContent:'center',alignItems:'center'}}>
    <ActivityIndicator size="large" color="#fff" />
    <Text style={{color:'#fff', marginTop:12}}>{message}</Text>
  </View>
);

export default LoadingOverlay;
