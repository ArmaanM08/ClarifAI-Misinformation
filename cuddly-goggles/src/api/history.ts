import client from './client';

export async function fetchHistory(page = 1, perPage = 20) {
  const res = await client.get('/history', {params: {page, per_page: perPage}});
  return res.data;
}

export async function deleteHistoryEntry(id: string) {
  const res = await client.delete(`/history/${id}`);
  return res.data;
}
