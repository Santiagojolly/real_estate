import { request } from './api';

export interface WatchlistItemPayload {
  property_id?: number;
  property_name: string;
  location: string;
  price?: number;
  score?: number;
}

export const watchlistService = {
  getWatchlist: () => {
    return request<any>('/watchlist');
  },
  addToWatchlist: (item: WatchlistItemPayload) => {
    return request<any>('/watchlist', {
      method: 'POST',
      body: JSON.stringify(item),
    });
  },
  removeFromWatchlist: (id: string) => {
    return request<any>(`/watchlist/${id}`, {
      method: 'DELETE',
    });
  },
};
