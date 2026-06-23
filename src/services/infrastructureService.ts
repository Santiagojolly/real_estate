import { request } from './api';

export const infrastructureService = {
  getInfrastructure: (location?: string) => {
    const query = location ? `?location=${encodeURIComponent(location)}` : '';
    return request<any>(`/infrastructure${query}`);
  },
  getStats: () => {
    return request<any>('/infrastructure/stats');
  },
  getGrowthZones: () => {
    return request<any[]>('/infrastructure/growth-zones');
  },
};
