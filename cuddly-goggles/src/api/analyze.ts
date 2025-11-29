import client from './client';

export async function analyzeScreenshot({base64, agent_mode}: {base64: string; agent_mode?: string}) {
  const payload = {image_base64: base64, agent_mode};
  const res = await client.post('/analyze-screenshot', payload);
  return res.data;
}

export async function postAgentAnswer(analysisId: string, answer: string) {
  const res = await client.post(`/agent/${analysisId}/answer`, {answer});
  return res.data;
}

export async function followupClaim(analysisId: string, claimId: string) {
  const res = await client.post(`/analysis/${analysisId}/followup`, {claim_id: claimId});
  return res.data;
}
