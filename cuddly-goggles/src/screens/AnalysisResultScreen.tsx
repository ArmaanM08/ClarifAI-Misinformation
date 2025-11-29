import React, {useState} from 'react';
import {ScrollView, View} from 'react-native';
import {Button, Text, Snackbar} from 'react-native-paper';
import useAnalysisStore from '../store/useAnalysisStore';
import VerdictCard from '../components/VerdictCard';
import ClaimCard from '../components/ClaimCard';
import EvidenceList from '../components/EvidenceList';
import TimelineStrip from '../components/TimelineStrip';
import AgentLog from '../components/AgentLog';
import MicroQuestionModal from './MicroQuestionModal';
import {postAgentAnswer, followupClaim} from '../api/analyze';

const AnalysisResultScreen = () => {
  const analysis = useAnalysisStore(s => s.current);
  const [modalVisible, setModalVisible] = useState(false);
  const [question, setQuestion] = useState('');
  const [snackbar, setSnackbar] = useState('');

  const handleMicroQuestion = (q: string) => {
    setQuestion(q);
    setModalVisible(true);
  };

  const handleSubmitAnswer = async (answer: string) => {
    if (!analysis) return;
    await postAgentAnswer(analysis.id, answer);
    setModalVisible(false);
    setSnackbar('Answer submitted');
  };

  const handleFollowup = async (claimId: string) => {
    if (!analysis) return;
    await followupClaim(analysis.id, claimId);
    setSnackbar('Follow up requested');
  };

  if (!analysis) {
    return (
      <View style={{flex:1, justifyContent:'center', alignItems:'center'}}>
        <Text>No analysis yet</Text>
      </View>
    );
  }

  const timelineItems = analysis.claims.map((c: any, idx: number) => ({
    time: Date.now() - idx * 1000,
    label: c.text.slice(0, 20)
  }));

  return (
    <View style={{flex:1}}>
      <ScrollView>
        <VerdictCard verdict={analysis.verdict} />
        {analysis.claims.map((claim: any) => (
          <View key={claim.id}>
            <ClaimCard claim={claim} onFollowup={handleFollowup} />
            <EvidenceList items={claim.evidence} />
          </View>
        ))}
        <TimelineStrip items={timelineItems} />
        <AgentLog log={analysis.agentLog} />
      </ScrollView>
      <MicroQuestionModal
        visible={modalVisible}
        question={question}
        onDismiss={() => setModalVisible(false)}
        onSubmit={handleSubmitAnswer}
      />
      <Snackbar visible={!!snackbar} onDismiss={() => setSnackbar('')} duration={2000}>
        {snackbar}
      </Snackbar>
      <Button onPress={() => handleMicroQuestion('Need more context?')} style={{margin:16}}>
        Simulate micro question
      </Button>
    </View>
  );
};

export default AnalysisResultScreen;
