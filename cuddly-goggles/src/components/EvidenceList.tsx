import React from 'react';
import {View} from 'react-native';
import {List, Text} from 'react-native-paper';
import {Evidence} from '../types/api';

const EvidenceList = ({items}:{items:Evidence[]}) => {
  return (
    <View style={{margin:8}}>
      {items.map(e => (
        <List.Item
          key={e.id}
          title={e.text}
          description={e.source}
          left={props => <List.Icon {...props} icon="file-document" />}
        />
      ))}
      {items.length===0 && <Text style={{margin:8}}>No evidence found.</Text>}
    </View>
  );
};

export default EvidenceList;
