export interface Company {
  id: number;
  name: string;
  name_cn: string;
  description?: string;
  website?: string;
  is_competitor: boolean;
  created_at?: string;
}

export interface Product {
  id: number;
  company_id: number;
  name: string;
  name_cn: string;
  category?: string;
  technical_params?: Record<string, string>;
  certifications?: string[];
  description?: string;
  source_url?: string;
  created_at?: string;
}

export interface Policy {
  id: number;
  title: string;
  issuing_body: string;
  publish_date: string;
  content: string;
  summary?: string;
  source_url: string;
  category?: string;
  raw_html_hash?: string;
  created_at?: string;
  updated_at?: string;
}

export interface PolicyMatch {
  id: number;
  policy_id: number;
  product_id: number;
  relevance_score: number;
  match_explanation?: string;
  matched_keywords?: string[];
  match_type: string;
  user_feedback?: string;
  created_at?: string;
  policy?: Policy;
  product?: Product;
}

export interface DashboardStats {
  total_policies: number;
  total_companies: number;
  total_products: number;
  total_matches: number;
  recent_policies: number;
}

export interface PolicyImpact {
  company_name: string;
  company_id: number;
  avg_relevance: number;
  max_relevance: number;
  match_count: number;
  top_keywords: string[];
}

export interface LandscapeItem {
  company_id: number;
  company_name: string;
  total_match_score: number;
  policy_coverage: number;
  avg_score: number;
}

export interface CompanyGap {
  policy_id: number;
  policy_title: string;
  issuing_body: string;
  publish_date: string;
  avg_relevance: number;
  gap_description?: string;
}

export interface CrawlSource {
  source: string;
  last_run?: string;
  status: string;
  items_found: number;
}

// Paginated response
export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
}
