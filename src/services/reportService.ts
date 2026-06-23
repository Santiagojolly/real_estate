import { request } from './api';

export const reportService = {
  getReports: () => {
    return request<any>('/reports');
  },
  getReport: (id: string) => {
    return request<any>(`/reports/${id}`);
  },
  deleteReport: (id: string) => {
    return request<any>(`/reports/${id}`, {
      method: 'DELETE',
    });
  },
};
