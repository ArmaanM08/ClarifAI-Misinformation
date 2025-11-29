import React, {useState} from 'react';
import {View} from 'react-native';
import {Modal, Portal, TextInput, Button, Text} from 'react-native-paper';

const MicroQuestionModal = ({visible, question, onSubmit, onDismiss}:any) => {
  const [answer, setAnswer] = useState('');
  return (
    <Portal>
      <Modal visible={visible} onDismiss={onDismiss} contentContainerStyle={{padding:16, backgroundColor:'white', margin:16}}>
        <Text variant="titleMedium">Agent needs your input</Text>
        <Text style={{marginVertical:8}}>{question}</Text>
        <TextInput value={answer} onChangeText={setAnswer} label="Answer" multiline />
        <Button mode="contained" onPress={() => onSubmit(answer)} style={{marginTop:16}}>Submit</Button>
      </Modal>
    </Portal>
  );
};

export default MicroQuestionModal;
