import React, {useEffect, useState} from 'react';
import {View} from 'react-native';
import {Text, Button, ProgressBar} from 'react-native-paper';
import {useAnalysisStore} from '../store/useAnalysisStore';
import {analyzeScreenshot} from '../api/analyze';
import parseAnalysis from '../utils/parseAnalysis';
import LoadingOverlay from '../components/LoadingOverlay';

const steps = ['OCR', 'Claims', 'Evidence', 'Agent followups', 'Done'];

const AnalysisProgressScreen = ({route, navigation}:any) => {
  const {capture} = route.params || {};
  const agentMode = useAnalysisStore(s => s.agentMode);
  const setAnalysis = useAnalysisStore(s => s.setAnalysis);
  const [currentStep, setCurrentStep] = useState(0);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const upload = async () => {
      if (!capture) return;
      let attempt = 0;
      const maxAttempts = 5;
      while (attempt < maxAttempts) {
        try {
          const res = await analyzeScreenshot({base64: capture.base64, agent_mode: agentMode});
          setAnalysis(parseAnalysis(res));
          navigation.replace('AnalysisResult');
          return;
        } catch (e) {
          attempt += 1;
          const delay = Math.pow(2, attempt) * 1000;
          await new Promise(resolve => setTimeout(resolve, delay));
        }
      }
      setError('Failed to analyze screenshot');
    };

    upload();
  }, [capture, agentMode, setAnalysis, navigation]);

  useEffect(() => {
    const interval = setInterval(() => {
      setCurrentStep(prev => (prev < steps.length - 1 ? prev + 1 : prev));
    }, 2000);
    return () => clearInterval(interval);
  }, []);

  return (
    <View style={{flex:1, padding:16}}>
      <Text variant="titleLarge">Analyzing screenshot</Text>
      <ProgressBar progress={(currentStep + 1) / steps.length} style={{marginVertical:16}} />
      <Text>{steps[currentStep]}</Text>
      {error && <Text style={{color:'red', marginTop:16}}>{error}</Text>}
      <Button onPress={() => navigation.goBack()} style={{marginTop:24}}>Cancel</Button>
      {!error && <LoadingOverlay message="Uploading" />}
    </View>
  );
};

export default AnalysisProgressScreen;
