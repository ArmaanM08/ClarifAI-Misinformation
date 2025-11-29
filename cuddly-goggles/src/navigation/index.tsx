import React from 'react';
import {createNativeStackNavigator} from '@react-navigation/native-stack';
import HomeScreen from '../screens/HomeScreen';
import OverlaySetupScreen from '../screens/OverlaySetupScreen';
import AnalysisProgressScreen from '../screens/AnalysisProgressScreen';
import AnalysisResultScreen from '../screens/AnalysisResultScreen';
import HistoryScreen from '../screens/HistoryScreen';
import {createNavigationContainerRef} from '@react-navigation/native';

export const navigationRef = createNavigationContainerRef();

const Stack = createNativeStackNavigator();

export const RootStack = () => (
  <Stack.Navigator initialRouteName="Home">
    <Stack.Screen name="Home" component={HomeScreen} />
    <Stack.Screen name="OverlaySetup" component={OverlaySetupScreen} />
    <Stack.Screen name="AnalysisProgress" component={AnalysisProgressScreen} />
    <Stack.Screen name="AnalysisResult" component={AnalysisResultScreen} />
    <Stack.Screen name="History" component={HistoryScreen} />
  </Stack.Navigator>
);

export default RootStack;
