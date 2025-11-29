import create from 'zustand';

type AgentMode = 'off' | 'conservative' | 'aggressive';

interface CaptureEvent {
  base64: string;
  timestamp?: number;
  metadata?: any;
}

interface AnalysisState {
  current: any | null;
  loading: boolean;
  agentMode: AgentMode;
  incomingCapture: CaptureEvent | null;
  setIncomingCapture: (c: CaptureEvent) => void;
  setAnalysis: (a: any) => void;
  setLoading: (l: boolean) => void;
  setAgentMode: (m: AgentMode) => void;
}

export const useAnalysisStore = create<AnalysisState>((set) => ({
  current: null,
  loading: false,
  agentMode: (process.env.DEFAULT_AGENT_MODE as AgentMode) || 'conservative',
  incomingCapture: null,
  setIncomingCapture: (c) => set({incomingCapture: c}),
  setAnalysis: (a) => set({current: a}),
  setLoading: (l) => set({loading: l}),
  setAgentMode: (m) => set({agentMode: m}),
}));

export default useAnalysisStore;
