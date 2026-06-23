import React, { createContext, useContext, useState, useCallback } from 'react';
import { propertyService } from '../services/propertyService';
import { watchlistService } from '../services/watchlistService';
import type { WatchlistItemPayload } from '../services/watchlistService';

interface PropertyContextType {
  properties: any[];
  watchlist: any[];
  loadingProperties: boolean;
  loadingWatchlist: boolean;
  error: string | null;
  fetchProperties: () => Promise<any[]>;
  fetchWatchlist: () => Promise<any[]>;
  addToWatchlist: (item: WatchlistItemPayload) => Promise<any>;
  removeFromWatchlist: (id: string) => Promise<void>;
  clearError: () => void;
}

const PropertyContext = createContext<PropertyContextType | undefined>(undefined);

export const PropertyProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [properties, setProperties] = useState<any[]>([]);
  const [watchlist, setWatchlist] = useState<any[]>([]);
  const [loadingProperties, setLoadingProperties] = useState<boolean>(false);
  const [loadingWatchlist, setLoadingWatchlist] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  const fetchProperties = useCallback(async () => {
    setLoadingProperties(true);
    setError(null);
    try {
      const data = await propertyService.getProperties();
      const list = data && data.properties ? data.properties : (Array.isArray(data) ? data : []);
      setProperties(list);
      setLoadingProperties(false);
      return list;
    } catch (err: any) {
      console.error('[PropertyContext] Fetch failed, using empty list:', err.message);
      setProperties([]);
      setLoadingProperties(false);
      return [];
    }
  }, []);

  const fetchWatchlist = useCallback(async () => {
    setLoadingWatchlist(true);
    setError(null);
    try {
      const data = await watchlistService.getWatchlist();
      setWatchlist(data || []);
      setLoadingWatchlist(false);
      return data || [];
    } catch (err: any) {
      setError(err.message || 'Failed to fetch watchlist');
      setLoadingWatchlist(false);
      return [];
    }
  }, []);

  const addToWatchlist = async (item: WatchlistItemPayload) => {
    setError(null);
    try {
      const data = await watchlistService.addToWatchlist(item);
      await fetchWatchlist(); // Refresh watchlist items
      return data;
    } catch (err: any) {
      setError(err.message || 'Failed to add to watchlist');
      throw err;
    }
  };

  const removeFromWatchlist = async (id: string) => {
    setError(null);
    try {
      await watchlistService.removeFromWatchlist(id);
      await fetchWatchlist(); // Refresh watchlist items
    } catch (err: any) {
      setError(err.message || 'Failed to remove from watchlist');
      throw err;
    }
  };

  const clearError = () => setError(null);

  return (
    <PropertyContext.Provider
      value={{
        properties,
        watchlist,
        loadingProperties,
        loadingWatchlist,
        error,
        fetchProperties,
        fetchWatchlist,
        addToWatchlist,
        removeFromWatchlist,
        clearError,
      }}
    >
      {children}
    </PropertyContext.Provider>
  );
};

export const useProperties = () => {
  const context = useContext(PropertyContext);
  if (context === undefined) {
    throw new Error('useProperties must be used within a PropertyProvider');
  }
  return context;
};
