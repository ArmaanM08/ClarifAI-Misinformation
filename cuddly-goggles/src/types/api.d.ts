export interface Evidence {
  id: string;
  text: string;
  source?: string;
  timestamp?: number | null;
}

export interface Claim {
  id: string;
  text: string;
  credibility: number;
  evidence: Evidence[];
}

export interface AnalysisResponse {
  id: string;
  verdict: string;
  claims: Claim[];
  agentLog: any[];
  raw?: any;
}
