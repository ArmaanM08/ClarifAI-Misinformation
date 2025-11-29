import React from 'react';
import {ScrollView, View, Text} from 'react-native';

const TimelineStrip = ({items}:{items:Array<{time:number; label:string}>}) => {
  return (
    <ScrollView horizontal style={{padding:8}}>
      {items.map((it, idx) => (
        <View key={idx} style={{padding:10, backgroundColor:'#eee', marginRight:8, borderRadius:8}}>
          <Text>{new Date(it.time).toLocaleTimeString()}</Text>
          <Text>{it.label}</Text>
        </View>
      ))}
    </ScrollView>
  );
};

export default TimelineStrip;
