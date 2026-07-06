import apiClient from './client';
import type { DashboardStats, PolicyImpact, LandscapeItem, CompanyGap } from '../models/types';

export async function fetchDashboardStats(): Promise<DashboardStats> {
  const res = await apiClient.get('/analysis/dashboard-stats');
  return res.data;
}

export async function fetchPolicyImpact(policyId: number): Promise<{
  policy_id: number;
  policy_title: string;
  impacts: PolicyImpact[];
}> {
  const res = await apiClient.get(`/analysis/policy-impact/${policyId}`);
  return res.data;
}

export async function fetchCompanyGap(companyId: number): Promise<{
  company_id: number;
  company_name: string;
  total_relevant_policies: number;
  gaps: CompanyGap[];
}> {
  const res = await apiClient.get(`/analysis/company-gap/${companyId}`);
  return res.data;
}

export async function fetchLandscape(): Promise<{
  items: LandscapeItem[];
  total_policies_analyzed: number;
}> {
  const res = await apiClient.get('/analysis/competitive-landscape');
  return res.data;
}
