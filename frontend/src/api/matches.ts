import apiClient from './client';
import type { PolicyMatch } from '../models/types';

export interface MatchFilter {
  page?: number;
  page_size?: number;
  policy_id?: number;
  product_id?: number;
  min_score?: number;
  feedback?: string;
}

export async function fetchMatches(filter: MatchFilter = {}): Promise<{
  items: PolicyMatch[];
  total: number;
  page: number;
  page_size: number;
}> {
  const params = { ...filter };
  Object.keys(params).forEach((k) => {
    if (params[k as keyof MatchFilter] === undefined) delete params[k as keyof MatchFilter];
  });
  const res = await apiClient.get('/matches', { params });
  return res.data;
}

export async function feedbackMatch(id: number, feedback: string): Promise<PolicyMatch> {
  const res = await apiClient.post(`/matches/${id}/feedback`, { feedback });
  return res.data;
}

export async function runAllMatches(): Promise<{ status: string; policies_processed: number; matches_created: number }> {
  const res = await apiClient.post('/matches/run-all');
  return res.data;
}
