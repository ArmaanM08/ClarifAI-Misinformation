import {AnalysisResponse, Claim, Evidence} from '../types/api';

export function parseAnalysis(raw: any): AnalysisResponse {
  // Normalizes a backend response into the app shape
  const id = raw.id || raw.analysis_id || 'unknown';
  const verdict = raw.verdict || raw.overall_verdict || 'unknown';
  const claims: Claim[] = (raw.claims || []).map((c: any) => ({
    id: c.id || c.claim_id,
    text: c.text || c.claim_text,
    credibility: c.credibility || c.score || 0,
    evidence: (c.evidence || []).map((e: any) => ({
      id: e.id || e.evidence_id,
      text: e.text || e.excerpt,
      source: e.source || e.url || '',
      timestamp: e.timestamp || null
    })) as Evidence[]
  }));

  const agentLog = raw.agent_log || raw.log || [];

  return {
    id,
    verdict,
    claims,
    agentLog,
    raw
  };
}

export default parseAnalysis;
