import { request } from './api';

export interface SearchPayload {
  budget: number;
  location: string;
  purpose: string;
  size: string;
}

export const analysisService = {
  search: (payload: SearchPayload) => {
    return request<any>('/analysis/search', {
      method: 'POST',
      body: JSON.stringify(payload),
      timeout: 300000, // 5 minutes — LLM pipeline with 3-provider fallback needs time
    });
  },
};
