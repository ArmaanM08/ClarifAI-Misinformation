import React from 'react';
import {View, ScrollView} from 'react-native';
import {List} from 'react-native-paper';

const AgentLog = ({log}:{log:any[]}) => {
  return (
    <ScrollView style={{maxHeight:200}}>
      {log.map((l, i) => (
        <List.Item key={i} title={l.role || l.type || 'agent'} description={l.text || JSON.stringify(l)} />
      ))}
    </ScrollView>
  );
};

export default AgentLog;
