import React, { createContext, useContext, useState } from 'react';
import { analysisService } from '../services/analysisService';
import type { SearchPayload } from '../services/analysisService';

interface AnalysisContextType {
  searchResults: any | null;
  selectedProperty: any | null;
  loading: boolean;
  error: string | null;
  runSearch: (payload: SearchPayload) => Promise<any>;
  setSearchResults: (results: any) => void;
  setSelectedProperty: (property: any) => void;
  clearError: () => void;
}

const AnalysisContext = createContext<AnalysisContextType | undefined>(undefined);

export const AnalysisProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [searchResults, setSearchResults] = useState<any | null>(null);
  const [selectedProperty, setSelectedPropertyState] = useState<any | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  const runSearch = async (payload: SearchPayload) => {
    setLoading(true);
    setError(null);
    try {
      const data = await analysisService.search(payload);
      setSearchResults(data);
      // Do not automatically select the property so the user can see the list of results
      setLoading(false);
      return data;
    } catch (err: any) {
      setError(err.message || 'Search analysis failed');
      setLoading(false);
      throw err;
    }
  };

  const setSelectedProperty = (property: any) => {
    setSelectedPropertyState(property);
  };

  const clearError = () => setError(null);

  return (
    <AnalysisContext.Provider
      value={{
        searchResults,
        selectedProperty,
        loading,
        error,
        runSearch,
        setSearchResults,
        setSelectedProperty,
        clearError,
      }}
    >
      {children}
    </AnalysisContext.Provider>
  );
};

export const useAnalysis = () => {
  const context = useContext(AnalysisContext);
  if (context === undefined) {
    throw new Error('useAnalysis must be used within an AnalysisProvider');
  }
  return context;
};
