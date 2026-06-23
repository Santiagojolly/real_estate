import { request } from './api';

export const propertyService = {
  getProperties: () => {
    return request<any>('/properties');
  },
  getProperty: (id: string) => {
    return request<any>(`/properties/${id}`);
  },
};
