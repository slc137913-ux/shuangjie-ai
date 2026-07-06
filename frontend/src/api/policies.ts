import apiClient from './client';
import type { Policy, PaginatedResponse } from '../models/types';

export interface PolicyFilter {
  page?: number;
  page_size?: number;
  issuing_body?: string;
  category?: string;
  keyword?: string;
  date_from?: string;
  date_to?: string;
}

export async function fetchPolicies(filter: PolicyFilter = {}): Promise<PaginatedResponse<Policy>> {
  const params = { ...filter };
  Object.keys(params).forEach((k) => {
    if (params[k as keyof PolicyFilter] === undefined) delete params[k as keyof PolicyFilter];
  });
  const res = await apiClient.get('/policies', { params });
  return res.data;
}

export async function fetchPolicy(id: number): Promise<Policy> {
  const res = await apiClient.get(`/policies/${id}`);
  return res.data;
}

export async function createPolicy(data: Partial<Policy>): Promise<Policy> {
  const res = await apiClient.post('/policies', data);
  return res.data;
}

export async function updatePolicy(id: number, data: Partial<Policy>): Promise<Policy> {
  const res = await apiClient.put(`/policies/${id}`, data);
  return res.data;
}

export async function deletePolicy(id: number): Promise<void> {
  await apiClient.delete(`/policies/${id}`);
}
