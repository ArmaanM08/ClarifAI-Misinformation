import React from 'react';
import {Card, Paragraph, Button, Text} from 'react-native-paper';
import {Claim} from '../types/api';

const ClaimCard = ({claim, onFollowup}:{claim:Claim; onFollowup:(id:string)=>void}) => {
  return (
    <Card style={{margin:8}}>
      <Card.Title title={`Claim`} subtitle={`${claim.credibility.toFixed(2)} credibility`} />
      <Card.Content>
        <Paragraph>{claim.text}</Paragraph>
      </Card.Content>
      <Card.Actions>
        <Button onPress={() => onFollowup(claim.id)}>Follow up</Button>
      </Card.Actions>
    </Card>
  );
};

export default ClaimCard;
