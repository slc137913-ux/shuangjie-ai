import apiClient from './client';
import type { Company, Product } from '../models/types';

export async function fetchCompanies(): Promise<{ items: Company[]; total: number }> {
  const res = await apiClient.get('/companies');
  return res.data;
}

export async function fetchCompany(id: number): Promise<Company> {
  const res = await apiClient.get(`/companies/${id}`);
  return res.data;
}

export async function createCompany(data: Partial<Company>): Promise<Company> {
  const res = await apiClient.post('/companies', data);
  return res.data;
}

export async function updateCompany(id: number, data: Partial<Company>): Promise<Company> {
  const res = await apiClient.put(`/companies/${id}`, data);
  return res.data;
}

export async function deleteCompany(id: number): Promise<void> {
  await apiClient.delete(`/companies/${id}`);
}

export async function fetchProducts(companyId: number): Promise<{ items: Product[]; total: number }> {
  const res = await apiClient.get(`/companies/${companyId}/products`);
  return res.data;
}

export async function createProduct(companyId: number, data: Partial<Product>): Promise<Product> {
  const res = await apiClient.post(`/companies/${companyId}/products`, data);
  return res.data;
}

export async function updateProduct(id: number, data: Partial<Product>): Promise<Product> {
  const res = await apiClient.put(`/products/${id}`, data);
  return res.data;
}

export async function deleteProduct(id: number): Promise<void> {
  await apiClient.delete(`/products/${id}`);
}
