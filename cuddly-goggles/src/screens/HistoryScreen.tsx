import React, {useEffect} from 'react';
import {View} from 'react-native';
import {List, Button, Text} from 'react-native-paper';
import {fetchHistory, deleteHistoryEntry} from '../api/history';
import useHistoryStore from '../store/useHistoryStore';

const HistoryScreen = ({navigation}:any) => {
  const items = useHistoryStore(s => s.items);
  const add = useHistoryStore(s => s.add);
  const remove = useHistoryStore(s => s.remove);

  useEffect(() => {
    const load = async () => {
      const res = await fetchHistory();
      (res.items || []).forEach((item: any) => add({
        id: item.id,
        timestamp: item.timestamp,
        title: item.title,
        summary: item.summary,
        raw: item
      }));
    };
    load();
  }, [add]);

  const handleDelete = async (id: string) => {
    await deleteHistoryEntry(id);
    remove(id);
  };

  return (
    <View style={{flex:1}}>
      {items.length === 0 && <Text style={{margin:16}}>No history yet.</Text>}
      {items.map(item => (
        <List.Item
          key={item.id}
          title={item.title || 'Analysis'}
          description={item.summary}
          onPress={() => navigation.navigate('AnalysisResult', {analysis: item.raw})}
          right={props => <Button {...props} onPress={() => handleDelete(item.id)}>Delete</Button>}
        />
      ))}
    </View>
  );
};

export default HistoryScreen;
