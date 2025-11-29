import React from 'react';
import {Card, Title, Paragraph, Chip} from 'react-native-paper';

const VerdictCard = ({verdict}:{verdict:string}) => {
  const color = verdict === 'misinfo' ? 'red' : verdict === 'unknown' ? 'gray' : 'green';
  return (
    <Card style={{margin: 8}}>
      <Card.Content>
        <Title>Verdict</Title>
        <Paragraph>{verdict}</Paragraph>
        <Chip style={{marginTop: 8}}>{verdict.toUpperCase()}</Chip>
      </Card.Content>
    </Card>
  );
};

export default VerdictCard;
